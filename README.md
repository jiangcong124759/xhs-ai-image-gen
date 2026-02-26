# 小红书AI图片生成器

自动化调用**即梦API（豆包大模型平台）**生成小红书风格的图片，支持批量生成、分类管理和元数据记录。

## 功能特性

- ✅ 自动化调用通义万相API生成图片
- ✅ 成都慢生活风格提示词库
- ✅ 批量生成支持
- ✅ 自动下载保存图片
- ✅ 生成元数据记录（方便后续配文）
- ✅ 防限流机制（自动延迟）
- ✅ 支持多种画幅比例（3:4、9:16、1:1）

## 项目结构

```
xhs-ai-image-gen/
├── config/
│   └── config.yaml          # 配置文件（API密钥等）
├── prompts/
│   └── chengdu_lifestyle.json   # 成都慢生活提示词库
├── src/
│   ├── config_loader.py     # 配置加载
│   ├── prompt_manager.py    # 提示词管理
│   ├── tongyi_generator.py  # 通义万相API核心
│   └── batch_generator.py   # 批量生成
├── output/
│   ├── images/              # 生成的图片
│   └── metadata/            # 元数据记录
├── main.py                  # 主程序入口
├── requirements.txt         # 依赖列表
└── README.md                # 使用说明
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. API密钥

你的API密钥已经在配置文件中：`c2ec3bd7-afba-468e-b7fd-0e51a09c71a8`

这是豆包大模型平台（火山引擎）的API密钥。

> 如需查看额度或管理密钥，访问：https://console.volcengine.com/ark/

### 3. 配置API密钥

编辑 `config/config.yaml`：

```yaml
ai_api:
  api_key: "sk-xxxxxxxxxxxxxxxx"  # 替换为你的API密钥
```

或者在终端设置环境变量（优先级更高）：
```bash
export DASHSCOPE_API_KEY="sk-xxxxxxxxxxxxxxxx"
```

### 4. 运行程序

```bash
# 生成单张图片（随机场景）
python3 main.py --single

# 批量生成（默认3张）
python3 main.py --batch --count 3

# 指定场景生成
python3 main.py --scene "院坝小憩" --count 5

# 查看场景详情
python3 main.py --details "院坝小憩"

# 使用自定义提示词（使用你提供的完整提示词）
python3 main.py --custom "生成一张成都都市丽人风格的日常写真..."

# 查看所有可用场景
python3 main.py --list

# 查看帮助
python3 main.py --help
```

## 提示词库

项目内置**成都都市丽人写真**风格提示词库，采用**陈漫摄影风格**，强调电影级影像叙事和胶片质感。

### 内置场景

| 场景ID | 场景名称 | 氛围 | 人物设定 |
|-------|---------|-----|---------|
| courtyard_relaxing | 院坝小憩 | 松弛惬意 | 25岁东方女子，瓜子脸，浅灰开衫+白长裙 |
| teahouse_afternoon | 茶馆午后 | 悠闲自在 | 手持盖碗茶，米色亚麻衬衫 |
| yulin_evening | 玉林黄昏 | 文艺随性 | 墨绿大衣+米色围巾，手持咖啡 |
| hotpot_window_view | 火锅窗景 | 满足温馨 | oversized毛衣，望向窗外 |

### 摄影风格特点

- **陈漫摄影风格** - 细节生动完美
- **电影级影像叙事** - 强烈的情绪表达
- **SuXMiC.Gir影像** - 名场面质感
- **胶片模拟** - 强烈的胶片颗粒感
- **低饱和度、低光感** - 真实感，人情味，故事感

你可以编辑 `prompts/chengdu_lifestyle.json` 添加更多场景和风格。

## 输出说明

生成的每张图片会保存两份：

1. **图片文件**：`output/images/img_{timestamp}.jpg`
2. **元数据**：`output/metadata/img_{timestamp}.json`

元数据包含：
- 使用的完整提示词
- 生成参数（比例、风格）
- 生成时间
- 场景标签
- 阿里云任务ID（方便追溯）

## 通义万相API说明

### 计费
- 新用户有**免费额度**（约50张）
- 后续按量付费，约 0.16元/张

### 支持的尺寸
| 比例 | 尺寸 | 适用场景 |
|-----|------|---------|
| 3:4 | 768×1024 | 小红书推荐 |
| 9:16 | 576×1024 | 手机全屏 |
| 1:1 | 1024×1024 | 头像/封面 |
| 4:3 | 1024×768 | 横版 |
| 16:9 | 1024×576 | 宽屏 |

### 生成时间
- 通常需要 **5-30秒** 一张
- 采用异步轮询机制，自动等待结果

## 常见问题

**Q: 提示"API密钥未配置"**
A: 检查 `config/config.yaml` 中的 `ai_api.api_key` 是否填写正确

**Q: 生成失败或超时**
A: 通义万相API有时繁忙，程序会自动重试3次。如果还是失败，可以稍后重试

**Q: 免费额度用完了**
A: 登录阿里云控制台充值，或等待每月免费额度重置

## 后续扩展

后续可以添加的功能：
- [ ] 文案自动生成模块（GPT接入）
- [ ] 图片自动添加水印/文字
- [ ] 小红书自动发布模块（需谨慎，存在封号风险）
- [ ] 支持其他AI绘图API（Midjourney、Stable Diffusion等）

## 更新日志

### v1.0.0 (2026-02-26)
- 初始版本发布
- 支持通义万相API（替代原即梦API）
- 内置成都慢生活提示词库
- 支持批量生成

---

**作者**：AI助手  
**License**：MIT
