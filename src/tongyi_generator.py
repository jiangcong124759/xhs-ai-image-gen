"""
通义万相API图片生成模块
阿里云DashScope平台的wanx-v1模型
文档：https://help.aliyun.com/document_detail/2589141.html
"""
import os
import time
import requests
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, Optional

from src.config_loader import ConfigLoader


class TongyiImageGenerator:
    """通义万相图片生成器"""
    
    def __init__(self, config_loader: ConfigLoader = None):
        self.config = config_loader or ConfigLoader()
        self.api_key = self.config.get('ai_api.api_key', '')
        if not self.api_key:
            raise ValueError("API密钥未配置，请检查 config/config.yaml 中的 ai_api.api_key")
        
        self.base_url = self.config.get('ai_api.base_url', 'https://dashscope.aliyuncs.com/api/v1')
        self.model = self.config.get('ai_api.model', 'wanx-v1')
        
        # 确保输出目录存在
        self.output_dir = Path(self.config.get('generation.output_dir', './output/images'))
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.metadata_dir = Path(self.config.get('generation.metadata_dir', './output/metadata'))
        self.metadata_dir.mkdir(parents=True, exist_ok=True)
    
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
        
        通义万相支持的参数：
        - prompt: 正向提示词（必填）
        - negative_prompt: 负面提示词
        - size: 图片尺寸，如 1024*1024, 1024*768 等
        - n: 生成数量（1-4）
        - seed: 随机种子
        """
        
        # 将比例转换为通义万相支持的尺寸
        size_map = {
            "1:1": "1024*1024",
            "3:4": "768*1024",    # 竖版，小红书推荐
            "9:16": "576*1024",   # 手机全屏
            "4:3": "1024*768",    # 横版
            "16:9": "1024*576"    # 宽屏
        }
        size = size_map.get(aspect_ratio, "768*1024")
        
        if negative_prompt is None:
            negative_prompt = "丑陋的，变形的，低质量的，模糊的，水印，文字，logo"
        
        # 构建请求
        url = f"{self.base_url}/services/aigc/text2image/image-synthesis"
        
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
            "X-DashScope-Async": "enable"  # 启用异步模式
        }
        
        payload = {
            "model": self.model,
            "input": {
                "prompt": prompt,
                "negative_prompt": negative_prompt
            },
            "parameters": {
                "size": size,
                "n": 1,
                **({"seed": seed} if seed else {})
            }
        }
        
        retry_times = self.config.get('generation.retry_times', 3)
        retry_delay = self.config.get('generation.retry_delay', 5)
        
        for attempt in range(retry_times):
            try:
                print(f"  正在提交生成任务... (尝试 {attempt + 1}/{retry_times})")
                
                # 第一步：提交任务
                response = requests.post(
                    url,
                    json=payload,
                    headers=headers,
                    timeout=30
                )
                response.raise_for_status()
                
                result = response.json()
                
                if 'output' in result and 'task_id' in result['output']:
                    task_id = result['output']['task_id']
                    print(f"  任务已提交，ID: {task_id}")
                    
                    # 第二步：轮询查询结果
                    image_url = self._wait_for_result(task_id, headers)
                    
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
                            "negative_prompt": negative_prompt,
                            "aspect_ratio": aspect_ratio,
                            "size": size,
                            "style": style,
                            "seed": seed,
                            "task_id": task_id,
                            "generated_at": datetime.now().isoformat(),
                            "image_url": image_url,
                            "local_path": str(image_path),
                            "model": self.model,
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
                else:
                    print(f"  ⚠️ 提交任务失败: {result}")
                    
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
    
    def _wait_for_result(self, task_id: str, headers: dict, max_wait: int = 300) -> Optional[str]:
        """
        轮询等待任务完成
        
        Args:
            task_id: 任务ID
            headers: 请求头
            max_wait: 最大等待时间（秒）
        """
        query_url = f"{self.base_url}/tasks/{task_id}"
        start_time = time.time()
        
        while time.time() - start_time < max_wait:
            try:
                response = requests.get(query_url, headers=headers, timeout=30)
                response.raise_for_status()
                
                result = response.json()
                
                if 'output' in result:
                    task_status = result['output'].get('task_status')
                    
                    if task_status == 'SUCCEEDED':
                        # 任务完成，获取图片URL
                        results = result['output'].get('results', [])
                        if results and len(results) > 0:
                            return results[0].get('url')
                    elif task_status == 'FAILED':
                        print(f"  ❌ 任务失败: {result['output'].get('message', '未知错误')}")
                        return None
                    elif task_status in ['PENDING', 'RUNNING']:
                        print(f"  ⏳ 任务处理中... ({task_status})")
                        time.sleep(3)  # 3秒轮询一次
                    else:
                        print(f"  ⚠️ 未知状态: {task_status}")
                        return None
                else:
                    print(f"  ⚠️ 查询结果异常: {result}")
                    return None
                    
            except Exception as e:
                print(f"  ⚠️ 查询失败: {e}")
                time.sleep(5)
        
        print(f"  ⏰ 等待超时")
        return None
    
    def _download_image(self, url: str, save_path: Path):
        """下载图片"""
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        
        with open(save_path, 'wb') as f:
            f.write(response.content)
    
    def _save_metadata(self, metadata: Dict[str, Any], save_path: Path):
        """保存元数据"""
        import json
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(metadata, f, ensure_ascii=False, indent=2)
