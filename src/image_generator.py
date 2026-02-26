"""
即梦API图片生成模块（豆包大模型平台）
API文档：https://www.volcengine.com/docs/82379/1330310
"""
import os
import time
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

from src.config_loader import ConfigLoader


class JimengImageGenerator:
    """即梦图片生成器（豆包大模型平台）"""
    
    def __init__(self, config_loader: ConfigLoader = None):
        self.config = config_loader or ConfigLoader()
        self.api_key = self.config.get('ai_api.api_key', '')
        if not self.api_key:
            raise ValueError("API密钥未配置，请检查 config/config.yaml 中的 ai_api.api_key")
        
        self.base_url = self.config.get('ai_api.base_url', 'https://ark.cn-beijing.volces.com/api/v3')
        self.model = self.config.get('ai_api.model', 'doubao-seedream-5-0-260128')
        
        # 确保输出目录存在
        self.output_dir = Path(self.config.get('generation.output_dir', './output/images'))
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.metadata_dir = Path(self.config.get('generation.metadata_dir', './output/metadata'))
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
        
        # 其他参数
        self.watermark = self.config.get('generation.watermark', True)
        self.size = self.config.get('generation.size', '2K')
    
    def generate_single(
        self,
        prompt: str,
        aspect_ratio: str = "3:4",
        style: str = "写实",
        negative_prompt: str = None,
        seed: int = None,
        metadata: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        生成单张图片
        
        即梦API参数说明：
        - model: 模型ID
        - prompt: 正向提示词
        - response_format: 返回格式 (url/b64_json)
        - size: 图片尺寸 (2K, 1080P等)
        - watermark: 是否添加水印
        - stream: 是否流式返回
        - sequential_image_generation: 连续图像生成
        """
        
        # 将比例转换为size参数
        size_map = {
            "1:1": "1080P",    # 正方形
            "3:4": "2K",       # 竖版（小红书推荐）
            "9:16": "2K",      # 手机全屏
            "4:3": "1080P",    # 横版
            "16:9": "1080P"    # 宽屏
        }
        size = size_map.get(aspect_ratio, self.size)
        
        if negative_prompt is None:
            negative_prompt = "丑陋的，变形的，低质量的，模糊的，多手指，畸形"
        
        # 组合正向提示词（加入风格和负面提示）
        full_prompt = f"{prompt}，{style}风格，高质量，精美的细节"
        
        # 构建API请求
        url = f"{self.base_url}/images/generations"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }
        
        payload = {
            "model": self.model,
            "prompt": full_prompt,
            "response_format": "url",
            "size": size,
            "stream": False,
            "watermark": self.watermark,
            "sequential_image_generation": "disabled"
        }
        
        retry_times = self.config.get('generation.retry_times', 3)
        retry_delay = self.config.get('generation.retry_delay', 5)
        
        for attempt in range(retry_times):
            try:
                print(f"  正在生成图片... (尝试 {attempt + 1}/{retry_times})")
                
                response = requests.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=120  # 即梦生成较慢，设置较长超时
                )
                response.raise_for_status()
                
                result = response.json()
                
                # 解析返回结果
                if 'data' in result and len(result['data']) > 0:
                    image_data = result['data'][0]
                    image_url = image_data.get('url') or image_data.get('b64_json')
                    
                    if image_url:
                        # 下载图片
                        timestamp = int(time.time())
                        filename = f"img_{timestamp}.jpg"
                        image_path = self.output_dir / filename
                        
                        self._download_image(image_url, image_path)
                        
                        # 保存元数据
                        meta = {
                            "filename": filename,
                            "prompt": prompt,
                            "full_prompt": full_prompt,
                            "negative_prompt": negative_prompt,
                            "aspect_ratio": aspect_ratio,
                            "size": size,
                            "style": style,
                            "seed": seed,
                            "generated_at": datetime.now().isoformat(),
                            "image_url": image_url,
                            "local_path": str(image_path),
                            "model": self.model,
                            "watermark": self.watermark,
                            **(metadata or {})
                        }
                        
                        meta_path = self.metadata_dir / f"{filename.replace('.jpg', '.json')}"
                        self._save_metadata(meta, meta_path)
                        
                        print(f"  ✅ 图片已保存: {image_path}")
                        print(f"  📝 元数据已保存: {meta_path}")
                        
                        return {
                            "success": True,
                            "image_path": str(image_path),
                            "metadata_path": str(meta_path),
                            "metadata": meta
                        }
                
                # 如果返回结果有问题
                print(f"  ⚠️ API返回异常: {result}")
                
            except requests.exceptions.Timeout:
                print(f"  ⏰ 请求超时（即梦生成较慢，请耐心等待）")
                if attempt < retry_times - 1:
                    print(f"  ⏳ {retry_delay}秒后重试...")
                    time.sleep(retry_delay)
            except requests.exceptions.RequestException as e:
                print(f"  ❌ 请求失败: {e}")
                if attempt < retry_times - 1:
                    print(f"  ⏳ {retry_delay}秒后重试...")
                    time.sleep(retry_delay)
            except Exception as e:
                print(f"  ❌ 错误: {e}")
                if attempt < retry_times - 1:
                    time.sleep(retry_delay)
        
        return {
            "success": False,
            "error": "达到最大重试次数，生成失败"
        }
    
    def _download_image(self, url: str, save_path: Path):
        """下载图片"""
        # 如果是base64编码的图片
        if url.startswith('data:image'):
            import base64
            # 提取base64数据
            header, encoded = url.split(',', 1)
            data = base64.b64decode(encoded)
            with open(save_path, 'wb') as f:
                f.write(data)
        else:
            # 普通URL下载
            response = requests.get(url, timeout=60)
            response.raise_for_status()
            with open(save_path, 'wb') as f:
                f.write(response.content)
    
    def _save_metadata(self, metadata: Dict[str, Any], save_path: Path):
        """保存元数据"""
        import json
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
