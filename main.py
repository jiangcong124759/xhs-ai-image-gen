#!/usr/bin/env python3
"""
小红书AI图片生成器 - 主程序入口

使用示例:
    python main.py --batch --count 3          # 批量生成3张
    python main.py --single                   # 生成单张测试
    python main.py --scene 茶馆 --count 5     # 指定场景生成5张
    python main.py --list                     # 列出所有场景
    python main.py --variations 茶馆          # 为茶馆场景生成多种风格
"""
import argparse
import sys
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.batch_generator import BatchGenerator


def main():
    parser = argparse.ArgumentParser(
        description='小红书AI图片生成器 - 自动化调用即梦API生成图片',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  python main.py --single                           # 生成单张测试
  python main.py --batch --count 3                  # 批量生成3张
  python main.py --scene "院坝小憩" --count 5       # 指定场景生成
  python main.py --list                             # 查看所有场景
  python main.py --details "院坝小憩"               # 查看场景详情
  python main.py --variations "院坝小憩"            # 多种风格变体
  python main.py --custom "你的自定义提示词"        # 使用自定义提示词
        """
    )
    
    parser.add_argument(
        '--single',
        action='store_true',
        help='生成单张图片（快速测试）'
    )
    
    parser.add_argument(
        '--batch',
        action='store_true',
        help='批量生成图片'
    )
    
    parser.add_argument(
        '--count',
        type=int,
        default=3,
        help='生成数量（默认3张，最多10张）'
    )
    
    parser.add_argument(
        '--scene',
        type=str,
        help='指定场景名称（如：老茶馆午后、院坝晒太阳等）'
    )
    
    parser.add_argument(
        '--ratio',
        type=str,
        default='3:4',
        choices=['3:4', '9:16', '1:1', '16:9'],
        help='画幅比例（默认3:4，小红书推荐）'
    )
    
    parser.add_argument(
        '--style',
        type=str,
        default='写实',
        help='图片风格（默认：写实）'
    )
    
    parser.add_argument(
        '--list',
        action='store_true',
        help='列出所有可用场景'
    )
    
    parser.add_argument(
        '--variations',
        type=str,
        metavar='SCENE',
        help='为指定场景生成多种风格的变体'
    )
    
    parser.add_argument(
        '--details',
        type=str,
        metavar='SCENE',
        help='查看指定场景的详细信息'
    )
    
    parser.add_argument(
        '--custom',
        type=str,
        metavar='PROMPT',
        help='使用自定义提示词生成（请用引号包裹）'
    )
    
    args = parser.parse_args()
    
    # 如果没有参数，显示帮助
    if len(sys.argv) == 1:
        parser.print_help()
        return
    
    # 初始化生成器
    generator = BatchGenerator()
    
    # 处理不同命令
    if args.list:
        generator.list_scenes()
    
    elif args.single:
        print("🎯 生成单张测试图片\n")
        results = generator.generate_batch(
            count=1,
            scene=args.scene,
            aspect_ratio=args.ratio,
            style=args.style
        )
    
    elif args.batch:
        # 限制最大数量
        count = min(args.count, 10)
        results = generator.generate_batch(
            count=count,
            scene=args.scene,
            aspect_ratio=args.ratio,
            style=args.style
        )
    
    elif args.variations:
        results = generator.generate_variations(
            scene_name=args.variations,
            count_per_style=2,
            aspect_ratio=args.ratio
        )
    
    elif args.details:
        generator.show_scene_details(args.details)
    
    elif args.custom:
        result = generator.generate_with_custom_prompt(
            custom_prompt=args.custom,
            aspect_ratio=args.ratio,
            style=args.style
        )
    
    else:
        parser.print_help()


if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️ 用户中断操作")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ 错误: {e}")
        sys.exit(1)
