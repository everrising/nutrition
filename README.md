# 🍎 智能营养分析系统

基于 Python 和大模型的智能营养分析系统，根据个人健康状况提供个性化饮食建议。

## ✨ 功能特性

| 功能 | 描述 |
|------|------|
| 📊 BMI计算 | 自动计算BMI指数并判断体重状况 |
| 🤖 AI分析 | 调用大模型API进行个性化健康分析 |
| 🫀 身体示意 | 交互式人体结构图，点击器官查看健康建议 |
| 🔍 器官深度分析 | AI生成各器官个性化健康建议 |
| 🍱 一周食谱 | 详细的7天饮食计划 |
| 🛒 购物清单 | 一周所需食材汇总 |
| 🏋️ 健身联动 | 一键跳转到 [gym_program](https://github.com/everrising/gym_program) 项目，自动传递用户信息 |

## 🛠️ 技术栈

- **后端**: Python + Flask
- **前端**: HTML5 + CSS3 + JavaScript + Jinja2
- **AI模型**: OpenAI API (兼容 GPT-3.5-turbo, GPT-4 等)

## 📋 项目结构

```
nutrition/
├── app.py                 # Flask 主应用
├── requirements.txt       # Python 依赖
├── .env.example           # 环境变量示例
├── README.md
├── templates/
│   ├── index.html         # 输入页面
│   └── result.html        # 结果页面（含健身计划跳转）
└── static/
    ├── css/style.css
    └── svg/human-body.svg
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
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-3.5-turbo
GYM_PROGRAM_URL=http://localhost:5001
```

> 未配置 `OPENAI_API_KEY` 时自动使用**演示模式**。

### 3. 启动服务

```bash
python app.py
```

访问: `http://localhost:5000`

## 🔗 与健身计划系统联动

本项目支持与 [gym_program](https://github.com/everrising/gym_program) 项目联动：

1. 在营养分析结果页面，点击「🏋️ 生成健身计划」按钮
2. 系统自动跳转至 `GYM_PROGRAM_URL` 配置的地址
3. 用户信息通过URL参数自动传递：
   - 身高、体重、年龄、性别
   - BMI指数及体重状况
   - 健康状况、饮食偏好、运动情况

### 配置步骤

```bash
# 1. 克隆健身计划项目
git clone https://github.com/everrising/gym_program.git

# 2. 进入项目目录并安装依赖
cd gym_program
pip install -r requirements.txt

# 3. 启动服务（默认端口 5001）
python app.py
```

## ⚠️ 注意事项

- 健康建议仅供参考，不构成医疗建议
- 演示模式使用预设数据，仅供体验界面
- 真实AI分析需要配置 OpenAI API 密钥
- 如有严重健康问题，请咨询专业医生

## 📄 许可证

MIT License
