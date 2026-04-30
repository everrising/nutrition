# 🍎 智能营养分析系统

基于 Python 和大模型的智能营养分析系统，根据个人健康状况提供个性化的日常饮食建议，并支持与健身计划系统联动。

## ✨ 功能特性

- **智能BMI计算**：自动计算BMI指数并判断体重状况
- **AI驱动分析**：调用大模型API进行个性化健康分析
- **身体示意系统**：交互式人体结构图，点击器官查看健康注意事项
- **器官深度分析**：结合个人健康数据，AI生成各器官个性化建议
- **一周食谱**：详细的7天饮食计划（早餐、午餐、晚餐、加餐）
- **购物清单**：一周所需食材汇总
- **健身计划联动**：一键跳转到gym_program项目，传递个人信息自动传递
- **演示模式**：无需API密钥即可体验完整功能

## 🛠️ 技术栈

- **后端**：Python + Flask
- **前端**：HTML5 + CSS3 + JavaScript + Jinja2
- **AI模型**：OpenAI API (兼容 GPT-3.5-turbo, GPT-4 等)
- **SVG图形**：交互式人体器官示意图

## 📋 项目结构

```
nutrition/
├── app.py                 # Flask 主应用
├── requirements.txt       # Python 依赖包
├── .env.example           # 环境变量示例
├── README.md              # 项目说明
├── templates/
│   ├── index.html         # 输入页面
│   └── result.html        # 结果页面（含健身计划跳转按钮）
└── static/
    ├── css/style.css      # 样式文件
    └── svg/human-body.svg # 人体器官示意图
```

## 🚀 快速开始

### 1. 安装依赖

```bash
cd d:\pythonproject\nutrition
pip install -r requirements.txt
```

### 2. 配置环境变量（可选）

复制 `.env.example` 为 `.env`：

```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-3.5-turbo
GYM_PROGRAM_URL=http://localhost:5001  # 健身计划系统地址
```

> 未配置 `OPENAI_API_KEY` 时自动使用**演示模式**。
> `GYM_PROGRAM_URL` 用于配置联动的健身计划系统地址。

### 3. 启动服务器

```bash
python app.py
```

访问：`http://localhost:5000`

## 🔗 与健身计划系统联动

本项目支持与同账号下的 `gym_program` 项目联动：

1. 在营养分析结果页面，点击「🏋️ 生成健身计划」按钮
2. 系统自动跳转至 `GYM_PROGRAM_URL` 配置的地址
3. 用户信息通过URL参数自动传递，包括：
   - 身高、体重、年龄、性别
   - BMI指数及体重状况
   - 健康状况、饮食偏好
   - 运动情况、特殊需求

## 📊 BMI 计算标准

| BMI 范围    | 体重状况 |
| --------- | ---- |
| < 18.5    | 偏瘦   |
| 18.5 - 24 | 正常   |
| 24 - 28   | 超重   |
| ≥ 28      | 肥胖   |

## ⚠️ 注意事项

- 健康建议仅供参考，不构成医疗建议
- 演示模式使用预设数据，仅供体验界面
- 真实AI分析需要配置 OpenAI API 密钥
- 如有严重健康问题，请咨询专业医生

## 📄 许可证

MIT License

> 本项目仅供学习和个人使用，请勿用于商业目的。
