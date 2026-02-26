"""
提示词管理模块 - 优化版
支持详细场景配置和自定义提示词
"""
import json
import random
from pathlib import Path
from typing import List, Dict, Any, Optional


class PromptManager:
    """管理提示词库"""
    
    def __init__(self, prompts_file: str = None):
        if prompts_file is None:
            current_dir = Path(__file__).parent.parent
            prompts_file = current_dir / "prompts" / "chengdu_lifestyle.json"
        
        self.prompts_file = Path(prompts_file)
        self._data = None
        self._load()
    
    def _load(self):
        """加载提示词库"""
        with open(self.prompts_file, 'r', encoding='utf-8') as f:
            self._data = json.load(f)
    
    def get_categories(self) -> List[str]:
        """获取所有分类"""
        return list(self._data['categories'].keys())
    
    def get_scenes(self, category: str = None) -> List[Dict[str, Any]]:
        """
        获取场景列表
        
        Args:
            category: 分类名称，为None则返回所有场景
        """
        if category:
            return self._data['categories'][category]['scenes']
        
        # 返回所有分类的所有场景
        all_scenes = []
        for cat_data in self._data['categories'].values():
            all_scenes.extend(cat_data['scenes'])
        return all_scenes
    
    def get_scene_by_name(self, scene_name: str) -> Optional[Dict[str, Any]]:
        """根据场景名称或ID查找场景"""
        scenes = self.get_scenes()
        for scene in scenes:
            if scene['name'] == scene_name or scene['id'] == scene_name:
                return scene
        return None
    
    def get_random_scene(self, category: str = None) -> Dict[str, Any]:
        """随机获取一个场景"""
        scenes = self.get_scenes(category)
        return random.choice(scenes)
    
    def generate_prompt(self, scene: Dict[str, Any], **overrides) -> str:
        """
        生成完整的提示词
        
        优先使用场景中预定义的完整prompt字段
        """
        # 如果场景有完整的prompt字段，直接使用
        if 'prompt' in scene and scene['prompt']:
            return scene['prompt']
        
        # 否则从模板生成
        template = scene.get('prompt_template', '')
        variables = scene.get('variables', {})
        
        # 为每个变量随机选择一个值
        selected_vars = {}
        for key, value in variables.items():
            if key in overrides:
                selected_vars[key] = overrides[key]
            elif isinstance(value, list):
                selected_vars[key] = random.choice(value)
            else:
                selected_vars[key] = value
        
        # 替换模板中的变量
        prompt = template.format(**selected_vars)
        
        return prompt
    
    def get_negative_prompt(self) -> str:
        """获取负面提示词"""
        return self._data['common_elements']['负面提示词']
    
    def get_technical_keywords(self) -> List[str]:
        """获取技术关键词"""
        return self._data['common_elements']['技术关键词']
    
    def get_photography_styles(self) -> List[str]:
        """获取摄影风格"""
        return self._data['common_elements']['摄影风格']
    
    def list_scenes_formatted(self) -> str:
        """格式化的场景列表，用于打印"""
        lines = ["📋 可用场景列表:\n"]
        
        for category in self.get_categories():
            lines.append(f"【{category}】")
            scenes = self.get_scenes(category)
            for scene in scenes:
                lines.append(f"  📍 {scene['name']} (ID: {scene['id']})")
                lines.append(f"     氛围: {scene['mood']}")
                lines.append(f"     标签: {', '.join(scene['tags'])}")
                # 显示人物信息
                if 'subject' in scene:
                    subject = scene['subject']
                    lines.append(f"     人物: {subject.get('age', '')} {subject.get('ethnicity', '')}{subject.get('gender', '')}")
                lines.append('')
        
        return '\n'.join(lines)
    
    def get_scene_details(self, scene_name: str) -> Optional[Dict[str, Any]]:
        """获取场景的详细信息"""
        scene = self.get_scene_by_name(scene_name)
        if not scene:
            return None
        
        return {
            "name": scene['name'],
            "id": scene['id'],
            "mood": scene['mood'],
            "tags": scene['tags'],
            "location": scene.get('location', ''),
            "outfit": scene.get('outfit', ''),
            "pose": scene.get('pose', ''),
            "lighting": scene.get('lighting', ''),
            "prompt_preview": scene.get('prompt', '')[:100] + '...' if scene.get('prompt') else '使用模板生成'
        }
