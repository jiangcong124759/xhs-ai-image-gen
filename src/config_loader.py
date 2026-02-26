"""
配置加载模块
"""
import os
import yaml
from pathlib import Path
from typing import Dict, Any


class ConfigLoader:
    """加载YAML配置文件"""
    
    def __init__(self, config_path: str = None):
        if config_path is None:
            # 默认配置文件路径
            current_dir = Path(__file__).parent.parent
            config_path = current_dir / "config" / "config.yaml"
        
        self.config_path = Path(config_path)
        self._config = None
    
    def load(self) -> Dict[str, Any]:
        """加载配置文件"""
        if not self.config_path.exists():
            raise FileNotFoundError(f"配置文件不存在: {self.config_path}")
        
        with open(self.config_path, 'r', encoding='utf-8') as f:
            self._config = yaml.safe_load(f)
        
        # 从环境变量读取API密钥（优先级高于配置文件）
        if os.getenv('JIMENG_API_KEY'):
            self._config['jimeng']['api_key'] = os.getenv('JIMENG_API_KEY')
        
        return self._config
    
    def get(self, key_path: str, default=None):
        """
        通过路径获取配置值
        例如：get('jimeng.api_key')
        """
        if self._config is None:
            self.load()
        
        keys = key_path.split('.')
        value = self._config
        
        for key in keys:
            if isinstance(value, dict) and key in value:
                value = value[key]
            else:
                return default
        
        return value
    
    @property
    def api_provider(self) -> str:
        """获取API提供商"""
        return self.get('ai_api.provider', 'tongyi')
    
    @property
    def api_key(self) -> str:
        """获取API密钥"""
        key = self.get('ai_api.api_key', '')
        if not key:
            raise ValueError("API密钥未配置，请检查 config/config.yaml 中的 ai_api.api_key")
        return key
    
    @property
    def api_base_url(self) -> str:
        """获取API基础URL"""
        return self.get('ai_api.base_url', 'https://dashscope.aliyuncs.com/api/v1')
    
    @property
    def output_dir(self) -> Path:
        """获取输出目录"""
        path = self.get('generation.output_dir', './output/images')
        return Path(path)
    
    @property
    def metadata_dir(self) -> Path:
        """获取元数据目录"""
        path = self.get('generation.metadata_dir', './output/metadata')
        return Path(path)
    
    @property
    def delay_between_calls(self) -> int:
        """获取API调用间隔"""
        return self.get('generation.delay_between_calls', 2)
    
    @property
    def retry_times(self) -> int:
        """获取重试次数"""
        return self.get('generation.retry_times', 3)
    
    @property
    def retry_delay(self) -> int:
        """获取重试间隔"""
        return self.get('generation.retry_delay', 5)
