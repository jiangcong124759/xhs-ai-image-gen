"""
批量生成模块
"""
import time
from typing import List, Dict, Any
from tqdm import tqdm

from src.image_generator import JimengImageGenerator
from src.prompt_manager import PromptManager
from src.config_loader import ConfigLoader


class BatchGenerator:
    """批量图片生成器"""
    
    def __init__(self):
        self.config = ConfigLoader()
        self.generator = JimengImageGenerator(self.config)
        self.prompt_manager = PromptManager()
        self.delay = self.config.delay_between_calls
    
    def generate_batch(
        self,
        count: int = 3,
        scene: str = None,
        aspect_ratio: str = "3:4",
        style: str = "写实"
    ) -> List[Dict[str, Any]]:
        """
        批量生成图片
        
        Args:
            count: 生成数量
            scene: 指定场景名称，为None则随机选择
            aspect_ratio: 画幅比例
            style: 风格
        """
        results = []
        
        print(f"🚀 开始批量生成 {count} 张图片...")
        print(f"   画幅比例: {aspect_ratio}, 风格: {style}")
        print()
        
        for i in tqdm(range(count), desc="生成进度"):
            # 获取场景和提示词
            if scene:
                scene_data = self.prompt_manager.get_scene_by_name(scene)
                if not scene_data:
                    print(f"⚠️ 未找到场景 '{scene}'，使用随机场景")
                    scene_data = self.prompt_manager.get_random_scene()
            else:
                scene_data = self.prompt_manager.get_random_scene()
            
            # 生成提示词
            prompt = self.prompt_manager.generate_prompt(scene_data)
            negative_prompt = self.prompt_manager.get_negative_prompt()
            
            print(f"\n📸 生成第 {i+1}/{count} 张")
            print(f"   场景: {scene_data['name']}")
            print(f"   氛围: {scene_data['mood']}")
            
            # 生成图片
            result = self.generator.generate_single(
                prompt=prompt,
                aspect_ratio=aspect_ratio,
                style=style,
                negative_prompt=negative_prompt,
                metadata={
                    "scene_id": scene_data['id'],
                    "scene_name": scene_data['name'],
                    "tags": scene_data['tags'],
                    "mood": scene_data['mood']
                }
            )
            
            results.append(result)
            
            # 延迟，防止限流
            if i < count - 1:  # 最后一张不需要延迟
                time.sleep(self.delay)
        
        # 统计结果
        success_count = sum(1 for r in results if r['success'])
        print(f"\n✅ 批量生成完成!")
        print(f"   成功: {success_count}/{count}")
        print(f"   失败: {count - success_count}/{count}")
        
        return results
    
    def generate_by_scene(
        self,
        scene_name: str,
        count: int = 3,
        aspect_ratio: str = "3:4",
        style: str = "写实"
    ) -> List[Dict[str, Any]]:
        """
        为指定场景生成多张图片
        
        Args:
            scene_name: 场景名称
            count: 每个场景生成数量
        """
        print(f"🎬 为场景 '{scene_name}' 生成 {count} 张图片\n")
        return self.generate_batch(count, scene_name, aspect_ratio, style)
    
    def generate_variations(
        self,
        scene_name: str,
        styles: List[str] = None,
        count_per_style: int = 2,
        aspect_ratio: str = "3:4"
    ) -> List[Dict[str, Any]]:
        """
        为一个场景生成多种风格的变体
        
        Args:
            scene_name: 场景名称
            styles: 风格列表，默认使用提示词库中的风格
            count_per_style: 每种风格生成数量
            aspect_ratio: 画幅比例
        """
        if styles is None:
            styles = ["写实", "胶片质感", "日系清新", "电影感"]
        
        scene_data = self.prompt_manager.get_scene_by_name(scene_name)
        if not scene_data:
            raise ValueError(f"未找到场景: {scene_name}")
        
        results = []
        
        print(f"🎨 为场景 '{scene_name}' 生成 {len(styles)} 种风格 × {count_per_style} 张 = {len(styles) * count_per_style} 张图片\n")
        
        for style in styles:
            print(f"🖌️ 正在生成风格: {style}")
            style_results = self.generate_batch(
                count=count_per_style,
                scene=scene_name,
                aspect_ratio=aspect_ratio,
                style=style
            )
            results.extend(style_results)
        
        return results
    
    def list_scenes(self) -> None:
        """列出所有可用场景"""
        print(self.prompt_manager.list_scenes_formatted())
    
    def show_scene_details(self, scene_name: str) -> None:
        """显示场景详细信息"""
        details = self.prompt_manager.get_scene_details(scene_name)
        if not details:
            print(f"⚠️ 未找到场景: {scene_name}")
            return
        
        print(f"\n📸 场景详情: {details['name']}")
        print(f"   ID: {details['id']}")
        print(f"   氛围: {details['mood']}")
        print(f"   标签: {', '.join(details['tags'])}")
        print(f"   地点: {details['location']}")
        print(f"   服装: {details['outfit']}")
        print(f"   动作: {details['pose']}")
        print(f"   光影: {details['lighting']}")
        print(f"   提示词预览: {details['prompt_preview']}")
        print()
    
    def generate_with_custom_prompt(self, custom_prompt: str, aspect_ratio: str = "3:4", style: str = "写实") -> Dict[str, Any]:
        """
        使用自定义提示词生成图片
        
        Args:
            custom_prompt: 自定义完整提示词
            aspect_ratio: 画幅比例
            style: 风格
        """
        print(f"🎨 使用自定义提示词生成图片\n")
        print(f"   画幅比例: {aspect_ratio}")
        print(f"   提示词: {custom_prompt[:80]}...")
        print()
        
        negative_prompt = self.prompt_manager.get_negative_prompt()
        
        result = self.generator.generate_single(
            prompt=custom_prompt,
            aspect_ratio=aspect_ratio,
            style=style,
            negative_prompt=negative_prompt,
            metadata={
                "scene_id": "custom",
                "scene_name": "自定义提示词",
                "tags": ["custom"],
                "mood": "custom",
                "custom_prompt": True
            }
        )
        
        return result
