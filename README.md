# 🍎 智能营养分析系统

基于 Python 和大模型的智能营养分析系统，根据个人健康状况提供个性化的日常饮食建议。

## ✨ 功能特性

- **智能BMI计算**：自动计算BMI指数并判断体重状况
- **AI驱动分析**：调用大模型API进行个性化健康分析
- **身体示意系统**：交互式人体结构图，点击器官查看健康注意事项
- **器官深度分析**：结合个人健康数据，AI生成各器官个性化建议
- **一周食谱**：详细的7天饮食计划（早餐、午餐、晚餐、加餐）
- **购物清单**：一周所需食材汇总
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
│   ├── index.html         # 输入页面（含身体示意系统）
│   └── result.html        # 结果页面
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

复制 `.env.example` 为 `.env`，填入 OpenAI API 密钥：

```env
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
OPENAI_MODEL=gpt-3.5-turbo
```

> 未配置API密钥时自动使用**演示模式**。

### 3. 启动服务器

```bash
python app.py
```

访问：`http://localhost:5000`

## 📖 使用指南

### 身体示意系统

1. 在首页右侧或结果页右侧看到人体结构图
2. 点击任意器官（大脑、心脏、肺部、肝脏、胃部、胰腺、肾脏、肠道、脊柱）
3. 弹出模态框显示该器官的：
   - 器官简介和基本建议
   - 关键营养素和推荐/避免食物
   - 需要关注的警示信号
4. 点击「深度AI分析」按钮，结合您输入的健康数据获取个性化建议

### BMI 计算标准

| BMI 范围 | 体重状况 | 建议 |
|---------|---------|------|
| < 18.5 | 偏瘦 | 适当增加热量摄入 |
| 18.5 - 24 | 正常 | 保持均衡饮食 |
| 24 - 28 | 超重 | 控制热量，增加运动 |
| ≥ 28 | 肥胖 | 建议咨询医生 |

## ⚠️ 注意事项

- 健康建议仅供参考，不构成医疗建议
- 演示模式使用预设数据，仅供体验界面
- 真实AI分析需要配置 OpenAI API 密钥
- 如有严重健康问题，请咨询专业医生

## 📝 常见问题

**Q: 如何使用真实AI分析？**

配置 `.env` 文件中的 `OPENAI_API_KEY` 即可。

**Q: 支持哪些大模型？**

兼容 OpenAI API 格式的模型，如 GPT-3.5-turbo、GPT-4 等。

**Q: 如何更换API供应商？**

修改 `app.py` 中 OpenAI 客户端初始化，添加 `base_url` 参数。

## 📄 许可证

MIT License

---

> 本项目仅供学习和个人使用，请勿用于商业目的。
