import os
import json
import base64
from io import BytesIO
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
app.config['SESSION_TYPE'] = 'filesystem'
app.config['SESSION_PERMANENT'] = False  # Session 关闭浏览器后自动清除

MAX_CONVERSATION_HISTORY = 50  # 最大对话历史记录数

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SVG_PATH = os.path.join(BASE_DIR, 'static', 'svg', 'human-body.svg')

def load_body_svg():
    """读取人体SVG文件"""
    try:
        with open(SVG_PATH, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"读取SVG文件失败: {e}")
        return ""

BODY_SVG = load_body_svg()

ORGAN_INFO = {
    "brain": {
        "name": "大脑",
        "description": "大脑是神经系统的控制中心，负责思维、记忆、情感和运动控制等功能。",
        "basic_advice": "保持充足睡眠，避免过度用脑，适当进行脑力训练如阅读、下棋等。",
        "key_nutrients": ["Omega-3脂肪酸", "维生素B族", "维生素E", "镁", "锌"],
        "recommended_foods": ["深海鱼类（三文鱼、鳕鱼）", "坚果（核桃、杏仁）", "绿叶蔬菜", "全谷物", "蓝莓", "牛油果"],
        "avoid_foods": ["过多咖啡因", "高糖食品", "加工食品", "酒精"],
        "warning_signs": ["经常性头痛", "记忆力下降", "注意力不集中", "失眠多梦", "情绪波动大"]
    },
    "heart": {
        "name": "心脏",
        "description": "心脏是循环系统的核心，负责将血液泵送到全身各组织器官。",
        "basic_advice": "保持规律运动，控制体重，戒烟限酒，定期体检监测血压和胆固醇。",
        "key_nutrients": ["Omega-3脂肪酸", "膳食纤维", "钾", "镁", "辅酶Q10", "维生素D"],
        "recommended_foods": ["深海鱼类", "橄榄油", "坚果", "绿叶蔬菜", "番茄", "燕麦", "豆类"],
        "avoid_foods": ["高脂肪肉类", "油炸食品", "高盐食品", "含糖饮料", "加工肉类"],
        "warning_signs": ["胸闷胸痛", "心悸气短", "下肢水肿", "疲劳乏力", "头晕目眩"]
    },
    "lungs": {
        "name": "肺部",
        "description": "肺部是呼吸系统的主要器官，负责气体交换，吸入氧气排出二氧化碳。",
        "basic_advice": "戒烟，避免二手烟和空气污染，适当进行有氧运动增强肺功能。",
        "key_nutrients": ["维生素C", "维生素E", "维生素A", "硒", "镁", "类黄酮"],
        "recommended_foods": ["柑橘类水果", "绿叶蔬菜", "胡萝卜", "大蒜", "生姜", "绿茶", "苹果"],
        "avoid_foods": ["辛辣刺激食物", "过多甜食", "油腻食物", "酒精", "冷饮"],
        "warning_signs": ["慢性咳嗽", "咳痰带血", "呼吸困难", "胸闷胸痛", "反复呼吸道感染"]
    },
    "liver": {
        "name": "肝脏",
        "description": "肝脏是人体最大的消化腺，负责代谢、解毒、蛋白质合成等重要功能。",
        "basic_advice": "限酒或戒酒，避免熬夜，谨慎用药，控制体重预防脂肪肝。",
        "key_nutrients": ["蛋白质", "维生素B族", "维生素C", "维生素E", "硒", "胆碱"],
        "recommended_foods": ["优质蛋白（鱼、蛋、奶、豆制品）", "绿叶蔬菜", "十字花科蔬菜", "枸杞", "绿茶", "低脂奶制品"],
        "avoid_foods": ["酒精", "高脂肪食物", "油炸食品", "加工肉类", "过多甜食", "生鱼片等生食"],
        "warning_signs": ["疲劳乏力", "食欲不振", "恶心呕吐", "皮肤发黄", "肝区疼痛", "腹胀"]
    },
    "stomach": {
        "name": "胃部",
        "description": "胃是消化系统的重要器官，负责储存、消化和分解食物。",
        "basic_advice": "规律饮食，细嚼慢咽，避免暴饮暴食，减少辛辣刺激食物。",
        "key_nutrients": ["蛋白质", "维生素B族", "锌", "膳食纤维", "益生菌"],
        "recommended_foods": ["小米粥", "山药", "南瓜", "养胃粥", "酸奶", "蒸煮类食物", "面食"],
        "avoid_foods": ["辛辣刺激", "生冷食物", "咖啡浓茶", "酒精", "油炸食品", "过酸过甜食物"],
        "warning_signs": ["胃痛胃胀", "反酸嗳气", "恶心呕吐", "食欲不振", "黑便", "消化不良"]
    },
    "pancreas": {
        "name": "胰腺",
        "description": "胰腺具有内分泌和外分泌功能，分泌消化酶和胰岛素等重要激素。",
        "basic_advice": "控制饮食，避免暴饮暴食，减少高脂肪食物，控制血糖水平。",
        "key_nutrients": ["蛋白质", "维生素B族", "维生素C", "维生素E", "镁", "锌"],
        "recommended_foods": ["低脂蛋白", "蔬菜", "全谷物", "健康脂肪（橄榄油）", "高纤维食物"],
        "avoid_foods": ["酒精", "高脂肪食物", "油炸食品", "高糖食品", "暴饮暴食"],
        "warning_signs": ["上腹痛", "恶心呕吐", "体重下降", "血糖异常", "脂肪泻", "消化不良"]
    },
    "kidneys": {
        "name": "肾脏",
        "description": "肾脏是泌尿系统的核心，负责过滤血液、排除废物、调节水电解质平衡。",
        "basic_advice": "充分饮水，不憋尿，控制血压血糖，避免滥用药物，定期检查肾功能。",
        "key_nutrients": ["水分", "维生素C", "维生素B6", "镁", "抗氧化剂"],
        "recommended_foods": ["充足饮水", "蔓越莓", "蓝莓", "西瓜", "冬瓜", "山药", "黑木耳"],
        "avoid_foods": ["高盐食品", "过量蛋白质", "酒精", "咖啡过量", "高嘌呤食物"],
        "warning_signs": ["水肿", "尿量异常", "尿色改变", "腰痛", "疲劳乏力", "高血压"]
    },
    "intestines": {
        "name": "肠道",
        "description": "肠道是消化系统的重要部分，负责营养吸收和废物排泄，也是人体最大的免疫器官。",
        "basic_advice": "高纤维饮食，规律排便，补充益生菌，避免滥用抗生素。",
        "key_nutrients": ["膳食纤维", "益生菌", "益生元", "水分", "维生素D"],
        "recommended_foods": ["高纤维蔬菜", "全谷物", "发酵食品（酸奶、泡菜）", "水果", "豆类", "充足饮水"],
        "avoid_foods": ["加工食品", "过多甜食", "油炸食品", "辛辣刺激", "酒精", "抗生素滥用"],
        "warning_signs": ["便秘", "腹泻", "腹胀腹痛", "便血", "体重异常变化", "肠道敏感"]
    },
    "spine": {
        "name": "脊柱",
        "description": "脊柱是人体的中轴骨骼，支撑身体，保护脊髓，参与运动。",
        "basic_advice": "保持正确姿势，避免久坐久站，适当运动增强核心肌群，注意保暖。",
        "key_nutrients": ["钙", "维生素D", "胶原蛋白", "镁", "磷", "维生素K"],
        "recommended_foods": ["奶制品", "豆制品", "绿叶蔬菜", "鱼类", "坚果", "富含胶原蛋白食物"],
        "avoid_foods": ["高盐食品", "过多咖啡因", "碳酸饮料", "酒精", "高糖食品"],
        "warning_signs": ["颈肩腰背痛", "肢体麻木", "活动受限", "姿势异常", "反复落枕"]
    }
}

FOOD_LINKS = {
    "三文鱼": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=进口三文鱼"},
            {"platform": "天猫超市", "url": "https://list.tmall.com/search_product.htm?q=新鲜三文鱼"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=三文鱼"}
        ],
        "tutorials": [
            {"title": "三文鱼刺身的正确做法", "url": "https://www.xiachufang.com/recipe/1000461/"},
            {"title": "香煎三文鱼配柠檬", "url": "https://www.xiachufang.com/recipe/1001202/"},
            {"title": "三文鱼寿司的制作方法", "url": "https://www.xiachufang.com/recipe/1002345/"}
        ]
    },
    "鸡胸肉": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=冷冻鸡胸肉"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=鸡胸肉 新鲜"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=鸡胸肉"}
        ],
        "tutorials": [
            {"title": "嫩滑多汁的香煎鸡胸肉", "url": "https://www.xiachufang.com/recipe/1003456/"},
            {"title": "鸡胸肉沙拉的健康做法", "url": "https://www.xiachufang.com/recipe/1004567/"},
            {"title": "烤箱版烤鸡胸肉", "url": "https://www.xiachufang.com/recipe/1005678/"}
        ]
    },
    "西兰花": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=新鲜西兰花"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=西兰花 新鲜"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=西兰花"}
        ],
        "tutorials": [
            {"title": "蒜蓉西兰花的家常做法", "url": "https://www.xiachufang.com/recipe/1006789/"},
            {"title": "清炒西兰花保持翠绿的技巧", "url": "https://www.xiachufang.com/recipe/1007890/"},
            {"title": "芝士焗西兰花", "url": "https://www.xiachufang.com/recipe/1008901/"}
        ]
    },
    "鸡蛋": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=土鸡蛋 新鲜"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=鸡蛋 新鲜"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=鸡蛋"}
        ],
        "tutorials": [
            {"title": "完美溏心蛋的煮法", "url": "https://www.xiachufang.com/recipe/1009012/"},
            {"title": "滑嫩蒸水蛋的秘诀", "url": "https://www.xiachufang.com/recipe/1010123/"},
            {"title": "番茄炒蛋的正确做法", "url": "https://www.xiachufang.com/recipe/1011234/"}
        ]
    },
    "牛奶": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=纯牛奶 全脂"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=纯牛奶 新鲜"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=牛奶"}
        ],
        "tutorials": [
            {"title": "自制酸奶的详细步骤", "url": "https://www.xiachufang.com/recipe/1012345/"},
            {"title": "牛奶炖蛋的嫩滑做法", "url": "https://www.xiachufang.com/recipe/1013456/"},
            {"title": "热牛奶的正确加热方式", "url": "https://www.xiachufang.com/recipe/1014567/"}
        ]
    },
    "燕麦": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=燕麦片 即食"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=燕麦片 无糖"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=燕麦"}
        ],
        "tutorials": [
            {"title": "隔夜燕麦的健康早餐", "url": "https://www.xiachufang.com/recipe/1015678/"},
            {"title": "燕麦粥的营养做法", "url": "https://www.xiachufang.com/recipe/1016789/"},
            {"title": "燕麦能量棒的制作", "url": "https://www.xiachufang.com/recipe/1017890/"}
        ]
    },
    "菠菜": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=新鲜菠菜"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=菠菜 新鲜"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=菠菜"}
        ],
        "tutorials": [
            {"title": "蒜蓉菠菜的家常做法", "url": "https://www.xiachufang.com/recipe/1018901/"},
            {"title": "菠菜蛋花汤的技巧", "url": "https://www.xiachufang.com/recipe/1019012/"},
            {"title": "凉拌菠菜的健康吃法", "url": "https://www.xiachufang.com/recipe/1020123/"}
        ]
    },
    "番茄": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=番茄 新鲜"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=西红柿 新鲜"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=番茄"}
        ],
        "tutorials": [
            {"title": "番茄炒蛋的经典做法", "url": "https://www.xiachufang.com/recipe/1021234/"},
            {"title": "番茄牛腩煲的详细步骤", "url": "https://www.xiachufang.com/recipe/1022345/"},
            {"title": "番茄沙拉的健康做法", "url": "https://www.xiachufang.com/recipe/1023456/"}
        ]
    },
    "苹果": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=红富士苹果 新鲜"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=苹果 新鲜"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=苹果"}
        ],
        "tutorials": [
            {"title": "苹果派的家常做法", "url": "https://www.xiachufang.com/recipe/1024567/"},
            {"title": "苹果沙拉的健康吃法", "url": "https://www.xiachufang.com/recipe/1025678/"},
            {"title": "烤苹果的营养做法", "url": "https://www.xiachufang.com/recipe/1026789/"}
        ]
    },
    "香蕉": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=香蕉 新鲜"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=香蕉 新鲜"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=香蕉"}
        ],
        "tutorials": [
            {"title": "香蕉奶昔的制作方法", "url": "https://www.xiachufang.com/recipe/1027890/"},
            {"title": "香蕉松饼的详细步骤", "url": "https://www.xiachufang.com/recipe/1028901/"},
            {"title": "烤香蕉的健康吃法", "url": "https://www.xiachufang.com/recipe/1029012/"}
        ]
    },
    "牛肉": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=牛腩 新鲜"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=牛肉 新鲜"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=牛肉"}
        ],
        "tutorials": [
            {"title": "番茄炖牛腩的详细做法", "url": "https://www.xiachufang.com/recipe/1030123/"},
            {"title": "黑椒牛排的煎制技巧", "url": "https://www.xiachufang.com/recipe/1031234/"},
            {"title": "牛肉炒芹菜的家常做法", "url": "https://www.xiachufang.com/recipe/1032345/"}
        ]
    },
    "酸奶": {
        "purchase_links": [
            {"platform": "京东", "url": "https://search.jd.com/Search?keyword=希腊酸奶 无糖"},
            {"platform": "天猫", "url": "https://list.tmall.com/search_product.htm?q=酸奶 无糖"},
            {"platform": "盒马", "url": "https://www.freshhema.com/search?keyword=酸奶"}
        ],
        "tutorials": [
            {"title": "自制酸奶的详细步骤", "url": "https://www.xiachufang.com/recipe/1033456/"},
            {"title": "酸奶水果沙拉的做法", "url": "https://www.xiachufang.com/recipe/1034567/"},
            {"title": "酸奶燕麦碗的健康早餐", "url": "https://www.xiachufang.com/recipe/1035678/"}
        ]
    }
}

OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')
MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
VISION_MODEL = os.getenv('OPENAI_VISION_MODEL', 'gpt-4o')

VISION_MODELS = ['gpt-4o', 'gpt-4-turbo', 'gpt-4-vision-preview', 'claude-3-opus', 'claude-3-sonnet']

client = None
if OPENAI_API_KEY:
    try:
        from openai import OpenAI
        client = OpenAI(api_key=OPENAI_API_KEY)
        print("OpenAI客户端初始化成功")
    except ImportError:
        print("OpenAI库未安装，将使用演示模式")
    except Exception as e:
        print(f"OpenAI客户端初始化失败: {e}")


def calculate_bmi(weight, height):
    """计算BMI指数"""
    if height <= 0:
        return None
    height_m = height / 100
    bmi = weight / (height_m ** 2)
    return round(bmi, 2)


def get_bmi_category(bmi):
    """根据BMI值判断体重状况"""
    if bmi < 18.5:
        return "偏瘦"
    elif 18.5 <= bmi < 24:
        return "正常"
    elif 24 <= bmi < 28:
        return "超重"
    else:
        return "肥胖"


def get_demo_result(user_info):
    """生成演示数据，在没有API密钥时使用"""
    bmi = user_info.get('bmi', 22)
    bmi_category = user_info.get('bmi_category', '正常')
    
    if bmi_category == "偏瘦":
        return {
            "overall_assessment": f"根据您提供的身高{user_info['height']}cm和体重{user_info['weight']}kg，您的BMI指数为{bmi}，属于偏瘦范围。建议您适当增加热量摄入，注重营养均衡，选择高热量但营养丰富的食物。",
            "nutritional_goals": "逐步增加体重，目标BMI达到18.5-24的正常范围。每日热量摄入建议比基础代谢率高出300-500大卡。注重优质蛋白质和复合碳水化合物的摄入。",
            "dietary_principles": "1. 少食多餐，每日5-6餐；2. 每餐包含优质蛋白质；3. 选择营养密度高的食物；4. 餐前避免大量饮水；5. 适量运动增加肌肉量。",
            "food_advice": {
                "recommended_foods": ["鸡胸肉、鱼肉、牛肉等优质蛋白", "鸡蛋、牛奶、酸奶等乳制品", "坚果、花生酱等高热量健康食品", "全谷物、糙米、燕麦等复合碳水", "牛油果、橄榄油等健康脂肪", "香蕉、芒果等高热量水果"],
                "avoid_foods": ["过度加工的垃圾食品", "含糖饮料", "过多的咖啡因", "餐前大量饮水", "过于清淡的食物"]
            },
            "weekly_meal_plan": [
                {"day": "周一", "breakfast": "燕麦粥50g+牛奶250ml+香蕉1根+坚果20g", "lunch": "米饭150g+煎鸡胸肉150g+清炒西兰花200g+牛油果半个", "dinner": "番茄牛肉意面（意面100g+牛肉100g+番茄200g）+芝士碎20g", "snacks": "酸奶200g+水果麦片30g / 花生酱三明治"},
                {"day": "周二", "breakfast": "鸡蛋灌饼2个+豆浆250ml+苹果1个", "lunch": "糙米饭150g+红烧排骨150g+蒜蓉空心菜200g+玉米汤", "dinner": "三文鱼150g+烤土豆200g+芦笋150g+黄油10g", "snacks": "坚果混合50g / 巧克力牛奶250ml"},
                {"day": "周三", "breakfast": "法式吐司3片+枫糖浆30ml+草莓100g+酸奶150g", "lunch": "意大利烩饭（米100g+蘑菇100g+芝士30g+黄油20g）+沙拉", "dinner": "咖喱鸡肉饭（米饭150g+鸡肉150g+土豆100g+胡萝卜100g）", "snacks": "香蕉奶昔（香蕉1根+牛奶200ml+冰淇淋50g）"},
                {"day": "周四", "breakfast": "包子3个+小米粥250ml+煮鸡蛋2个", "lunch": "扬州炒饭（米饭200g+虾仁50g+鸡蛋2个+青豆50g）+紫菜汤", "dinner": "烤鸡腿2个+红薯200g+凉拌菠菜150g", "snacks": "奶酪块50g+全麦饼干 / 芒果奶昔"},
                {"day": "周五", "breakfast": "燕麦牛奶粥（燕麦60g+牛奶300ml）+蓝莓50g+杏仁20g", "lunch": "日式猪排饭（米饭150g+猪排150g+卷心菜丝100g）+味增汤", "dinner": "牛肉火锅（牛肉200g+各种蔬菜300g+乌冬面100g）", "snacks": "提拉米苏1小块 / 花生酱配苹果片"},
                {"day": "周六", "breakfast": "煎饼果子2个+豆腐脑250ml+橙子1个", "lunch": "汉堡包2个（牛肉饼150g+面包+蔬菜）+薯条100g+可乐250ml", "dinner": "清蒸鲈鱼200g+米饭150g+上汤娃娃菜200g", "snacks": "豪华酸奶碗（酸奶300g+多种水果+麦片+坚果+蜂蜜）"},
                {"day": "周日", "breakfast": "华夫饼3块+奶油50g+蜂蜜20ml+混合水果", "lunch": "披萨12寸（芝士+蘑菇+火腿）+沙拉", "dinner": "红烧肉150g+米饭150g+清炒豆角200g+番茄蛋汤", "snacks": "自制奶昔（牛奶200ml+香蕉1根+蛋白粉30g+花生酱20g）"}
            ],
            "shopping_list": ["鸡胸肉500g、三文鱼200g、牛肉500g、排骨300g、鸡腿4个、猪排200g、鲈鱼1条", "鸡蛋20个、牛奶3盒、酸奶6盒、芝士100g、黄油50g、奶油100ml", "燕麦1包、全麦面包1条、意面2包、乌冬面1包、面粉1kg", "大米2kg、糙米1kg、红薯1kg、土豆1kg、玉米3根", "西兰花2个、芦笋1把、菠菜1把、空心菜1把、娃娃菜2棵、豆角1把", "番茄10个、胡萝卜3根、洋葱3个、蘑菇2盒、青豆1包", "香蕉10根、苹果6个、芒果3个、草莓2盒、蓝莓2盒、橙子6个", "坚果混合1包、杏仁1包、花生酱1瓶、橄榄油1瓶、枫糖浆1瓶", "蛋白粉1罐、冰淇淋1盒、巧克力牛奶2盒"],
            "lifestyle_advice": "1. 运动建议：每周进行3-4次力量训练，重点锻炼大肌群（胸、背、腿），每次45-60分钟。可配合轻度有氧运动如快走、游泳。2. 睡眠：保证每晚7-9小时高质量睡眠，睡眠是肌肉修复和生长的关键时期。3. 饮水：每日饮水2000-2500ml，但避免餐前30分钟大量饮水，以免影响食欲。4. 饮食习惯：细嚼慢咽，享受食物；选择自己喜欢的高热量营养食物；可以在餐后适当吃点甜点。5. 定期监测：每周称重1-2次，记录体重变化，根据情况调整饮食计划。"
        }
    elif bmi_category == "超重" or bmi_category == "肥胖":
        return {
            "overall_assessment": f"根据您提供的身高{user_info['height']}cm和体重{user_info['weight']}kg，您的BMI指数为{bmi}，属于{bmi_category}范围。建议您控制热量摄入，增加运动量，逐步减轻体重以改善健康状况。",
            "nutritional_goals": "每周减重0.5-1kg的健康速度，目标BMI达到18.5-24的正常范围。每日热量摄入建议比基础代谢率低300-500大卡。增加蛋白质摄入，减少精制碳水和添加糖。",
            "dietary_principles": "1. 控制总热量摄入；2. 增加膳食纤维和蛋白质；3. 减少精制碳水和添加糖；4. 选择低GI食物；5. 少食多餐，避免暴饮暴食；6. 多喝水。",
            "food_advice": {
                "recommended_foods": ["鸡胸肉、鱼肉、虾等低脂高蛋白", "绿叶蔬菜（菠菜、生菜、西兰花）", "全谷物（燕麦、糙米、全麦面包）", "豆类和豆制品", "低糖水果（苹果、蓝莓、柚子）", "绿茶、黑咖啡"],
                "avoid_foods": ["油炸食品和高脂肪肉类", "含糖饮料和甜点", "精制碳水（白米、白面）", "加工肉类和香肠", "酒精和高热量饮品", "夜宵和零食"]
            },
            "weekly_meal_plan": [
                {"day": "周一", "breakfast": "水煮蛋2个+全麦面包2片+脱脂牛奶200ml+小番茄100g", "lunch": "糙米饭100g+清蒸鲈鱼120g+蒜蓉西兰花200g+紫菜蛋花汤", "dinner": "烤鸡胸肉120g+烤蔬菜（茄子、彩椒、西葫芦）200g+玉米半根", "snacks": "苹果1个 / 原味希腊酸奶100g"},
                {"day": "周二", "breakfast": "燕麦粥（燕麦40g+水250ml）+煮鸡蛋1个+蓝莓50g", "lunch": "藜麦沙拉（藜麦50g+鸡胸肉100g+混合生菜200g+樱桃番茄+牛油果1/4个）", "dinner": "冬瓜丸子汤（瘦肉丸100g+冬瓜200g）+凉拌菠菜150g", "snacks": "柚子2瓣 / 小黄瓜2根"},
                {"day": "周三", "breakfast": "蔬菜蛋饼（鸡蛋2个+菠菜50g+蘑菇50g）+无糖豆浆200ml", "lunch": "杂粮饭100g+香煎三文鱼100g+清炒芥兰200g", "dinner": "番茄牛肉汤（牛肉80g+番茄200g+金针菇100g）+凉拌海带丝", "snacks": "橙子1个 / 原味坚果15g"},
                {"day": "周四", "breakfast": "全麦三明治（全麦面包2片+煎蛋+生菜+番茄）+黑咖啡", "lunch": "日式荞麦面（荞麦面80g+虾仁50g+香菇+青菜）+味增汤", "dinner": "清蒸虾150g+蒜蓉娃娃菜200g+红薯100g", "snacks": "草莓100g / 脱脂牛奶150ml"},
                {"day": "周五", "breakfast": "希腊酸奶碗（无糖希腊酸奶200g+蓝莓+草莓+亚麻籽10g）", "lunch": "糙米蛋炒饭（糙米100g+鸡蛋1个+虾仁50g+青豆30g）+紫菜汤", "dinner": "水煮牛肉（牛肉100g+豆芽200g+金针菇100g）少辣版", "snacks": "猕猴桃1个 / 小番茄100g"},
                {"day": "周六", "breakfast": "蔬菜沙拉（生菜150g+煮鸡蛋1个+牛油果1/4个+樱桃番茄）+橄榄油醋汁", "lunch": "烤鱼套餐（龙利鱼150g+烤芦笋200g+烤小土豆100g）", "dinner": "菌菇鸡汤（去皮鸡腿100g+各种菇类200g）+清炒空心菜", "snacks": "苹果1个 / 原味希腊酸奶100g"},
                {"day": "周日", "breakfast": "燕麦水果杯（燕麦40g+脱脂牛奶150ml+香蕉半根+蓝莓）", "lunch": "牛肉蔬菜锅（瘦牛肉100g+各种蔬菜300g+魔芋丝50g）", "dinner": "虾仁滑蛋（虾仁100g+鸡蛋2个）+清炒西兰花200g", "snacks": "柚子2瓣 / 小黄瓜2根"}
            ],
            "shopping_list": ["鸡胸肉500g、三文鱼200g、鲈鱼1条、龙利鱼200g、瘦牛肉300g、去皮鸡腿2个", "虾仁300g、虾150g、瘦猪肉丸150g", "鸡蛋20个、脱脂牛奶3盒、无糖希腊酸奶3盒", "燕麦1包、全麦面包1条、糙米1kg、藜麦1包、荞麦面1包", "红薯1kg、玉米3根、小土豆1kg、魔芋丝2包", "西兰花2个、芦笋1把、菠菜2把、空心菜2把、芥兰1把", "生菜2棵、娃娃菜2棵、紫甘蓝1/4个、彩椒3个、西葫芦2个", "冬瓜1个、茄子2个、番茄10个、黄瓜5根、小番茄2盒", "香菇2盒、金针菇3包、各种菇类混合1包、海带丝2包", "苹果6个、香蕉4根、蓝莓2盒、草莓2盒、猕猴桃4个、柚子2个", "橄榄油1瓶、亚麻籽1包、绿茶1包、黑咖啡1盒"],
            "lifestyle_advice": "1. 运动建议：每周进行5次有氧运动，每次45-60分钟，如快走、慢跑、游泳、骑自行车等。配合2-3次力量训练，增加肌肉量提高基础代谢。2. 睡眠：保证每晚7-8小时睡眠，睡眠不足会影响瘦素分泌，增加食欲。3. 饮水：每日饮水2000-3000ml，餐前30分钟喝水可减少进食量。4. 饮食习惯：细嚼慢咽，每口饭咀嚼20次；使用小盘子；记录饮食日记；避免边看电视边吃饭。5. 定期监测：每周称重1次，固定时间；测量腰围、臀围等体围；记录运动和饮食情况。"
        }
    else:
        return {
            "overall_assessment": f"根据您提供的身高{user_info['height']}cm和体重{user_info['weight']}kg，您的BMI指数为{bmi}，属于正常范围。恭喜您保持了良好的体重状态！建议您继续保持均衡饮食和规律运动，维持当前的健康状态。",
            "nutritional_goals": "维持当前健康体重，BMI保持在18.5-24范围内。均衡摄入三大营养素，保证维生素和矿物质的充足摄入。预防慢性疾病，延缓衰老。",
            "dietary_principles": "1. 食物多样，谷类为主，粗细搭配；2. 多吃蔬菜水果和薯类；3. 每天吃奶类、大豆或其制品；4. 常吃适量的鱼、禽、蛋和瘦肉；5. 减少烹调油用量，吃清淡少盐膳食；6. 食不过量，天天运动，保持健康体重。",
            "food_advice": {
                "recommended_foods": ["全谷物（燕麦、糙米、全麦、小米）", "新鲜蔬菜（深色蔬菜占一半以上）", "新鲜水果（每天200-350g）", "优质蛋白（鱼、禽、蛋、奶、豆）", "坚果和种子（适量）", "充足的水分"],
                "avoid_foods": ["过多的油炸食品", "含糖饮料和甜点", "过多的红肉和加工肉类", "高盐食品和腌制品", "反式脂肪酸（人造奶油、起酥油）", "过量饮酒"]
            },
            "weekly_meal_plan": [
                {"day": "周一", "breakfast": "全麦面包2片+水煮蛋1个+牛奶200ml+猕猴桃1个", "lunch": "米饭120g+清蒸鲈鱼120g+蒜蓉西兰花200g+番茄蛋花汤", "dinner": "杂粮粥（小米+燕麦+红豆）1碗+凉拌菠菜150g+蒸南瓜100g", "snacks": "苹果1个 / 原味酸奶100g"},
                {"day": "周二", "breakfast": "燕麦粥（燕麦50g+牛奶200ml）+蓝莓50g+杏仁10g", "lunch": "藜麦鸡肉沙拉（藜麦50g+鸡胸肉100g+混合生菜200g+樱桃番茄+牛油果1/4个）", "dinner": "玉米排骨汤（玉米1根+排骨100g+胡萝卜50g）+清炒空心菜200g", "snacks": "香蕉半根 / 小番茄100g"},
                {"day": "周三", "breakfast": "蔬菜蛋饼（鸡蛋2个+菠菜50g+胡萝卜30g）+豆浆200ml", "lunch": "糙米饭120g+香煎三文鱼100g+清炒芥兰200g+紫菜汤", "dinner": "山药粥（大米50g+山药100g）+清蒸虾100g+凉拌木耳", "snacks": "橙子1个 / 原味坚果15g"},
                {"day": "周四", "breakfast": "全麦三明治（全麦面包2片+煎蛋+生菜+番茄）+黑咖啡", "lunch": "日式荞麦面（荞麦面80g+虾仁50g+香菇+青菜）+味增汤", "dinner": "红薯粥（大米40g+红薯100g）+豆腐炖白菜（豆腐150g+白菜200g）", "snacks": "草莓100g / 牛奶150ml"},
                {"day": "周五", "breakfast": "希腊酸奶碗（希腊酸奶200g+蓝莓+草莓+燕麦30g）", "lunch": "番茄牛肉烩饭（大米100g+牛肉100g+番茄200g+洋葱50g）", "dinner": "小米粥1碗+清蒸鳕鱼100g+清炒西兰花200g", "snacks": "猕猴桃1个 / 小番茄100g"},
                {"day": "周六", "breakfast": "南瓜小米粥（南瓜100g+小米50g）+煮鸡蛋1个+凉拌黄瓜", "lunch": "海鲜粥（大米80g+虾50g+鱿鱼50g+香菇+青菜）", "dinner": "紫薯150g+烤鸡胸肉100g+烤蔬菜（彩椒、茄子、西葫芦）200g", "snacks": "苹果1个 / 原味酸奶100g"},
                {"day": "周日", "breakfast": "燕麦水果杯（燕麦40g+牛奶150ml+香蕉半根+蓝莓）", "lunch": "牛肉蔬菜锅（牛肉100g+各种蔬菜300g+豆腐100g）+杂粮馒头1个", "dinner": "银耳莲子百合汤+全麦面包2片+凉拌菠菜", "snacks": "柚子2瓣 / 小黄瓜2根"}
            ],
            "shopping_list": ["鸡胸肉300g、三文鱼200g、鲈鱼1条、鳕鱼150g、牛肉300g、排骨150g", "虾仁200g、虾200g、鱿鱼100g", "鸡蛋20个、牛奶3盒、原味酸奶3盒、希腊酸奶2盒、豆浆2盒", "燕麦1包、全麦面包2条、大米2kg、小米1kg、糙米1kg、藜麦1包", "荞麦面1包、玉米3根、红薯1kg、紫薯1kg、山药1根、南瓜1个", "西兰花2个、菠菜2把、空心菜2把、芥兰1把、生菜2棵", "娃娃菜2棵、白菜1棵、紫甘蓝1/4个、彩椒3个、西葫芦2个、茄子2个", "黄瓜5根、小番茄2盒、胡萝卜3根、洋葱3个、土豆3个", "香菇2盒、金针菇2包、木耳1包、银耳1包、莲子1包、百合1包", "豆腐3块、腐竹1包", "苹果6个、香蕉6根、蓝莓2盒、草莓2盒、猕猴桃4个、橙子6个、柚子1个", "橄榄油1瓶、亚麻籽油1瓶、原味坚果混合1包、杏仁1包"],
            "lifestyle_advice": "1. 运动建议：每周进行至少150分钟中等强度有氧运动，如快走、慢跑、游泳、骑自行车等。配合2-3次力量训练，每次20-30分钟。每天活动累计6000-10000步。2. 睡眠：保证每晚7-8小时高质量睡眠，固定作息时间，避免熬夜。3. 饮水：每日饮水1500-2000ml，少量多次，不要等到口渴才喝水。4. 饮食习惯：三餐规律，定时定量；早餐吃好，午餐吃饱，晚餐吃少；细嚼慢咽；控制零食摄入；减少外卖。5. 定期体检：每年至少进行1次全面体检，关注血压、血糖、血脂等指标。6. 心理调节：保持积极乐观的心态，学会释放压力，培养健康的兴趣爱好。"
        }


def call_llm_api(user_info):
    """调用大模型API生成饮食建议"""
    if not client or not OPENAI_API_KEY:
        print("使用演示模式...")
        return get_demo_result(user_info)
    
    prompt = f"""你是一位专业的营养师和健康顾问。请根据以下用户信息，提供专业的饮食建议、健康分析和一周的饮食食谱。

用户信息：
- 身高：{user_info.get('height', '未知')} cm
- 体重：{user_info.get('weight', '未知')} kg
- BMI指数：{user_info.get('bmi', '未知')}
- 体重状况：{user_info.get('bmi_category', '未知')}
- 年龄：{user_info.get('age', '未知')} 岁
- 性别：{user_info.get('gender', '未知')}
- 健康状况：{user_info.get('health_info', '无特殊情况')}
- 饮食偏好：{user_info.get('diet_preference', '无特殊偏好')}
- 运动情况：{user_info.get('exercise', '偶尔运动')}
- 特殊需求：{user_info.get('special_needs', '无')}

请按以下JSON格式返回结果：

{{
    "overall_assessment": "整体健康状况分析，包括BMI分析、营养需求评估",
    "nutritional_goals": "营养目标和建议，如：控制热量摄入、增加蛋白质等",
    "dietary_principles": "饮食原则，如：少食多餐、少油少盐等",
    "food_advice": {{
        "recommended_foods": ["推荐食物1", "推荐食物2", "..."],
        "avoid_foods": ["避免食物1", "避免食物2", "..."]
    }},
    "weekly_meal_plan": [
        {{
            "day": "周一",
            "breakfast": "早餐食谱及食材",
            "lunch": "午餐食谱及食材",
            "dinner": "晚餐食谱及食材",
            "snacks": "加餐建议"
        }},
        {{
            "day": "周二",
            "breakfast": "早餐食谱及食材",
            "lunch": "午餐食谱及食材",
            "dinner": "晚餐食谱及食材",
            "snacks": "加餐建议"
        }},
        {{
            "day": "周三",
            "breakfast": "早餐食谱及食材",
            "lunch": "午餐食谱及食材",
            "dinner": "晚餐食谱及食材",
            "snacks": "加餐建议"
        }},
        {{
            "day": "周四",
            "breakfast": "早餐食谱及食材",
            "lunch": "午餐食谱及食材",
            "dinner": "晚餐食谱及食材",
            "snacks": "加餐建议"
        }},
        {{
            "day": "周五",
            "breakfast": "早餐食谱及食材",
            "lunch": "午餐食谱及食材",
            "dinner": "晚餐食谱及食材",
            "snacks": "加餐建议"
        }},
        {{
            "day": "周六",
            "breakfast": "早餐食谱及食材",
            "lunch": "午餐食谱及食材",
            "dinner": "晚餐食谱及食材",
            "snacks": "加餐建议"
        }},
        {{
            "day": "周日",
            "breakfast": "早餐食谱及食材",
            "lunch": "午餐食谱及食材",
            "dinner": "晚餐食谱及食材",
            "snacks": "加餐建议"
        }}
    ],
    "shopping_list": ["周一至周日所需食材清单汇总"],
    "lifestyle_advice": "生活方式建议，包括运动、睡眠、饮水等"
}}

请确保返回的是有效的JSON格式，不要包含任何其他文字。"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "你是一位专业的营养师，擅长根据个人健康状况提供个性化的饮食建议。请始终用中文回答。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=4000
        )

        result = response.choices[0].message.content
        
        json_start = result.find('{')
        json_end = result.rfind('}') + 1
        if json_start != -1 and json_end > json_start:
            result = result[json_start:json_end]
        
        return json.loads(result)
    except Exception as e:
        print(f"API调用错误: {e}，使用演示模式")
        return get_demo_result(user_info)


@app.route('/')
def index():
    """首页 - 输入表单"""
    return render_template('index.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    """分析用户输入并调用大模型"""
    try:
        height = float(request.form.get('height', 0))
        weight = float(request.form.get('weight', 0))
        age = int(request.form.get('age', 0))
        gender = request.form.get('gender', '未知')
        health_info = request.form.get('health_info', '无特殊情况')
        diet_preference = request.form.get('diet_preference', '无特殊偏好')
        exercise = request.form.get('exercise', '偶尔运动')
        special_needs = request.form.get('special_needs', '无')

        if height <= 0 or weight <= 0:
            flash('请输入有效的身高和体重！', 'error')
            return redirect(url_for('index'))

        bmi = calculate_bmi(weight, height)
        bmi_category = get_bmi_category(bmi)

        user_info = {
            'height': height,
            'weight': weight,
            'age': age,
            'gender': gender,
            'health_info': health_info,
            'diet_preference': diet_preference,
            'exercise': exercise,
            'special_needs': special_needs,
            'bmi': bmi,
            'bmi_category': bmi_category
        }

        result = call_llm_api(user_info)

        if result is None:
            flash('AI分析失败，请稍后重试。', 'error')
            return redirect(url_for('index'))

        return render_template('result.html', user_info=user_info, result=result, organ_info=ORGAN_INFO, body_svg=BODY_SVG, food_links=FOOD_LINKS)

    except ValueError as e:
        flash('请输入有效的数值！', 'error')
        return redirect(url_for('index'))
    except Exception as e:
        print(f"错误: {e}")
        flash('处理过程中发生错误，请稍后重试。', 'error')
        return redirect(url_for('index'))


@app.route('/analyze-organ', methods=['POST'])
def analyze_organ():
    """分析特定器官的健康状况"""
    try:
        data = request.get_json()
        organ_id = data.get('organ_id')
        organ_name = data.get('organ_name')
        user_info = data.get('user_info', {})

        if not organ_id or organ_id not in ORGAN_INFO:
            return jsonify({
                'success': False,
                'message': '无效的器官ID'
            }), 400

        organ_basic = ORGAN_INFO.get(organ_id, {})

        if client and OPENAI_API_KEY:
            analysis = call_organ_llm_api(organ_id, organ_name, user_info, organ_basic)
        else:
            analysis = get_demo_organ_analysis(organ_id, organ_name, user_info, organ_basic)

        return jsonify({
            'success': True,
            'analysis': analysis
        })

    except Exception as e:
        print(f"器官分析错误: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


def call_organ_llm_api(organ_id, organ_name, user_info, organ_basic):
    """调用大模型进行器官个性化分析"""
    prompt = f"""你是一位专业的营养师和健康顾问。请根据以下用户信息，针对{organ_name}提供个性化的健康分析和饮食建议。

用户健康信息：
- 身高：{user_info.get('height', '未提供')} cm
- 体重：{user_info.get('weight', '未提供')} kg
- 年龄：{user_info.get('age', '未提供')} 岁
- 性别：{user_info.get('gender', '未知')}
- 健康状况：{user_info.get('health_info', '无特殊情况')}
- 饮食偏好：{user_info.get('diet_preference', '无特殊偏好')}
- 运动情况：{user_info.get('exercise', '偶尔运动')}
- 特殊需求：{user_info.get('special_needs', '无')}

{organ_name}基本信息：
- 简介：{organ_basic.get('description', '')}
- 关键营养素：{', '.join(organ_basic.get('key_nutrients', []))}
- 推荐食物：{', '.join(organ_basic.get('recommended_foods', []))}
- 避免食物：{', '.join(organ_basic.get('avoid_foods', []))}

请按以下JSON格式返回个性化分析结果：

{{
    "overall_assessment": "基于用户信息对该器官的整体健康评估",
    "risk_analysis": "根据用户的健康状况，分析该器官可能存在的风险或需要关注的问题",
    "personalized_advice": "针对该器官的个性化健康建议",
    "dietary_recommendations": "针对该器官的个性化饮食建议，结合用户的健康状况和饮食偏好",
    "lifestyle_tips": "生活方式建议，包括运动、睡眠、作息等方面"
}}

请确保返回的是有效的JSON格式，不要包含任何其他文字。"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "你是一位专业的营养师和健康顾问，擅长根据个人健康状况提供针对特定器官的个性化建议。请始终用中文回答。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=2000
        )

        result = response.choices[0].message.content
        
        json_start = result.find('{')
        json_end = result.rfind('}') + 1
        if json_start != -1 and json_end > json_start:
            result = result[json_start:json_end]
        
        return json.loads(result)
    except Exception as e:
        print(f"器官API调用错误: {e}，使用演示模式")
        return get_demo_organ_analysis(organ_id, organ_name, user_info, organ_basic)


def get_demo_organ_analysis(organ_id, organ_name, user_info, organ_basic):
    """生成器官分析的演示数据"""
    health_info = user_info.get('health_info', '无特殊情况')
    bmi_category = user_info.get('bmi_category', '未知')
    age = user_info.get('age')

    overall_assessment = f"根据您提供的信息，您的{organ_name}整体状况需要关注。"
    risk_analysis = f"结合您的健康状况（{health_info}），建议您关注{organ_name}的保养。"
    
    if bmi_category in ['超重', '肥胖']:
        risk_analysis += f" 考虑到您的体重状况（{bmi_category}），需要特别注意控制饮食和增加运动，这对{organ_name}健康非常重要。"
    
    if age and int(age) > 50:
        risk_analysis += f" 随着年龄增长，{organ_name}功能可能逐渐下降，建议定期检查并注意保养。"

    personalized_advice = f"建议您定期关注{organ_name}的健康状况，保持良好的生活习惯。"
    personalized_advice += f" 关键营养素包括：{', '.join(organ_basic.get('key_nutrients', []))}。"
    
    dietary_recommendations = f"推荐食物：{', '.join(organ_basic.get('recommended_foods', []))}。"
    dietary_recommendations += f" 建议减少或避免：{', '.join(organ_basic.get('avoid_foods', []))}。"

    lifestyle_tips = "保持规律作息，避免熬夜；适量运动，增强体质；保持心情愉悦，减少压力。"
    lifestyle_tips += f" {organ_basic.get('basic_advice', '')}"

    return {
        "overall_assessment": overall_assessment,
        "risk_analysis": risk_analysis,
        "personalized_advice": personalized_advice,
        "dietary_recommendations": dietary_recommendations,
        "lifestyle_tips": lifestyle_tips
    }


# ==================== 对话历史和用户画像功能 ====================

def init_conversation():
    """初始化对话历史"""
    if 'conversation_history' not in session:
        session['conversation_history'] = []
        session['user_profile'] = {
            "health_concerns": [],
            "dietary_preferences": [],
            "lifestyle_habits": [],
            "health_goals": [],
            "summary": "尚未有足够的对话信息生成用户画像"
        }
        session.modified = True


def add_conversation_message(role, content):
    """添加对话消息到历史记录"""
    init_conversation()
    
    conversation_history = session['conversation_history']
    conversation_history.append({
        "role": role,
        "content": content,
        "timestamp": str(os.times()[4])  # 使用时间戳
    })
    
    # 限制对话历史长度
    if len(conversation_history) > MAX_CONVERSATION_HISTORY:
        conversation_history = conversation_history[-MAX_CONVERSATION_HISTORY:]
    
    session['conversation_history'] = conversation_history
    session.modified = True


def generate_user_profile():
    """根据对话历史生成用户画像"""
    init_conversation()
    
    conversation_history = session.get('conversation_history', [])
    
    if len(conversation_history) < 3:
        return {
            "success": True,
            "profile": {
                "health_concerns": [],
                "dietary_preferences": [],
                "lifestyle_habits": [],
                "health_goals": [],
                "summary": "对话信息不足，请继续与AI助手交流以生成更准确的用户画像"
            }
        }
    
    # 构建对话历史文本
    conversation_text = ""
    for msg in conversation_history:
        role = "用户" if msg['role'] == 'user' else "AI助手"
        conversation_text += f"{role}: {msg['content']}\n"
    
    if client and OPENAI_API_KEY:
        return call_llm_for_user_profile(conversation_text)
    else:
        return get_demo_user_profile(conversation_text)


def call_llm_for_user_profile(conversation_text):
    """调用大模型分析对话历史生成用户画像"""
    prompt = f"""你是一位专业的健康顾问和营养师。请分析以下用户与AI助手的对话历史，提取用户的健康相关信息，并生成一个详细的用户画像。

对话历史：
{conversation_text}

请按以下JSON格式返回用户画像：
{{
    "health_concerns": ["列出用户提到的健康问题或担忧，如：高血压、糖尿病、关节疼痛等"],
    "dietary_preferences": ["列出用户的饮食偏好，如：素食、喜欢辛辣食物、对某些食物过敏等"],
    "lifestyle_habits": ["列出用户的生活习惯，如：运动频率、睡眠情况、吸烟饮酒等"],
    "health_goals": ["列出用户的健康目标，如：减重、增肌、改善睡眠等"],
    "summary": "用一段简洁的文字综合描述这个用户的整体健康状况、主要关注点和需求"
}}

请确保返回的是有效的JSON格式，不要包含任何其他文字。"""

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "你是一位专业的健康顾问，擅长从对话中提取用户的健康相关信息。请始终用中文回答。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.5,
            max_tokens=2000
        )

        result = response.choices[0].message.content
        
        json_start = result.find('{')
        json_end = result.rfind('}') + 1
        if json_start != -1 and json_end > json_start:
            result = result[json_start:json_end]
        
        profile = json.loads(result)
        
        # 更新session中的用户画像
        session['user_profile'] = profile
        session.modified = True
        
        return {
            "success": True,
            "profile": profile
        }
    except Exception as e:
        print(f"用户画像生成错误: {e}，使用演示模式")
        return get_demo_user_profile(conversation_text)


def get_demo_user_profile(conversation_text):
    """生成演示用户画像"""
    # 简单的关键词匹配
    health_concerns = []
    dietary_preferences = []
    lifestyle_habits = []
    health_goals = []
    
    # 检查常见关键词
    text_lower = conversation_text.lower()
    
    if '高血压' in text_lower or '血压高' in text_lower:
        health_concerns.append("高血压")
    if '糖尿病' in text_lower or '血糖高' in text_lower:
        health_concerns.append("糖尿病")
    if '关节' in text_lower or '膝盖' in text_lower or '腰' in text_lower:
        health_concerns.append("关节问题")
    if '睡眠' in text_lower or '失眠' in text_lower:
        health_concerns.append("睡眠问题")
    if '过敏' in text_lower:
        health_concerns.append("食物过敏")
    
    if '素食' in text_lower:
        dietary_preferences.append("素食主义")
    if '辣' in text_lower:
        dietary_preferences.append("喜欢辛辣食物")
    if '海鲜' in text_lower:
        dietary_preferences.append("喜欢海鲜")
    if '水果' in text_lower:
        dietary_preferences.append("喜欢水果")
    
    if '运动' in text_lower or '锻炼' in text_lower or '健身' in text_lower:
        lifestyle_habits.append("有运动习惯")
    if '熬夜' in text_lower or '晚睡' in text_lower:
        lifestyle_habits.append("经常熬夜")
    if '烟' in text_lower:
        lifestyle_habits.append("吸烟")
    if '酒' in text_lower:
        lifestyle_habits.append("饮酒")
    
    if '减重' in text_lower or '减肥' in text_lower or '瘦' in text_lower:
        health_goals.append("减轻体重")
    if '增肌' in text_lower or '肌肉' in text_lower:
        health_goals.append("增加肌肉")
    if '健康' in text_lower:
        health_goals.append("保持健康")
    
    # 默认值
    if not health_concerns:
        health_concerns = ["暂无明显健康问题"]
    if not dietary_preferences:
        dietary_preferences = ["暂无特殊饮食偏好"]
    if not lifestyle_habits:
        lifestyle_habits = ["生活习惯一般，需要更多信息"]
    if not health_goals:
        health_goals = ["保持健康生活方式"]
    
    summary = "根据对话历史分析，该用户整体健康状况良好，暂无明显的严重健康问题。建议继续保持均衡饮食和规律运动，定期关注身体健康状况。"
    
    profile = {
        "health_concerns": health_concerns,
        "dietary_preferences": dietary_preferences,
        "lifestyle_habits": lifestyle_habits,
        "health_goals": health_goals,
        "summary": summary
    }
    
    # 更新session中的用户画像
    session['user_profile'] = profile
    session.modified = True
    
    return {
        "success": True,
        "profile": profile
    }


@app.route('/chat', methods=['POST'])
def chat():
    """处理用户聊天请求"""
    try:
        data = request.get_json()
        user_message = data.get('message', '').strip()
        
        if not user_message:
            return jsonify({
                'success': False,
                'message': '请输入消息'
            }), 400
        
        init_conversation()
        
        # 添加用户消息到历史
        add_conversation_message('user', user_message)
        
        # 获取对话历史
        conversation_history = session.get('conversation_history', [])
        
        # 生成AI回复
        if client and OPENAI_API_KEY:
            ai_response = call_llm_for_chat(conversation_history, user_message)
        else:
            ai_response = get_demo_chat_response(user_message)
        
        # 添加AI回复到历史
        add_conversation_message('assistant', ai_response)
        
        return jsonify({
            'success': True,
            'response': ai_response,
            'conversation_count': len(conversation_history)
        })
        
    except Exception as e:
        print(f"聊天处理错误: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


def call_llm_for_chat(conversation_history, user_message):
    """调用大模型进行聊天"""
    # 构建消息列表
    messages = [
        {"role": "system", "content": "你是一位专业的营养师和健康顾问，擅长解答关于饮食、营养、健康生活方式的问题。请用友好、专业的语气回答用户的问题。请始终用中文回答。"}
    ]
    
    # 添加历史对话（只保留最近的10条）
    recent_history = conversation_history[-10:] if len(conversation_history) > 10 else conversation_history
    for msg in recent_history:
        messages.append({
            "role": msg['role'],
            "content": msg['content']
        })
    
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            temperature=0.7,
            max_tokens=1000
        )
        
        return response.choices[0].message.content
    except Exception as e:
        print(f"聊天API调用错误: {e}，使用演示模式")
        return get_demo_chat_response(user_message)


def get_demo_chat_response(user_message):
    """生成演示聊天回复"""
    responses = [
        "感谢您的提问！作为您的健康顾问，我很乐意为您提供帮助。关于您的问题，建议您保持均衡饮食，多吃新鲜蔬菜水果，适量运动，保持良好的睡眠习惯。",
        "这是一个很好的问题！在健康饮食方面，我建议您遵循以下原则：食物多样，谷类为主；多吃蔬果、奶类、大豆；适量吃鱼、禽、蛋、瘦肉；少盐少油，控糖限酒。",
        "非常感谢您的咨询！根据您的问题，我建议您关注以下几点：保持规律的饮食习惯，每天吃早餐；控制每餐的分量，避免暴饮暴食；多喝水，少喝含糖饮料；适量运动，保持健康体重。",
        "您好！关于健康生活方式，我有以下建议：每天至少运动30分钟；保证7-8小时的睡眠；学会管理压力，保持心情愉悦；定期体检，及时发现健康问题。",
        "这是一个很重要的话题！在营养方面，您需要注意：蛋白质是身体的重要组成部分，建议每天摄入足够的优质蛋白；碳水化合物是能量的主要来源，建议选择全谷物；脂肪也是必需的，但要选择健康的脂肪来源。"
    ]
    
    import random
    return random.choice(responses)


@app.route('/get-profile', methods=['GET'])
def get_profile():
    """获取当前用户画像"""
    try:
        init_conversation()
        
        # 尝试更新用户画像
        profile_result = generate_user_profile()
        
        if profile_result['success']:
            return jsonify({
                'success': True,
                'profile': profile_result['profile'],
                'conversation_count': len(session.get('conversation_history', []))
            })
        else:
            return jsonify({
                'success': False,
                'message': '无法生成用户画像'
            }), 500
            
    except Exception as e:
        print(f"获取用户画像错误: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


@app.route('/clear-conversation', methods=['POST'])
def clear_conversation():
    """清除对话历史和用户画像"""
    try:
        if 'conversation_history' in session:
            session.pop('conversation_history')
        if 'user_profile' in session:
            session.pop('user_profile')
        session.modified = True
        
        return jsonify({
            'success': True,
            'message': '对话历史已清除'
        })
    except Exception as e:
        print(f"清除对话错误: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


# ==================== 图片识别功能 ====================

@app.route('/analyze-image', methods=['POST'])
def analyze_image():
    """分析上传的图片，识别食物并判断健康程度和营养价值"""
    try:
        if 'image' not in request.files:
            return jsonify({
                'success': False,
                'message': '没有上传图片'
            }), 400
        
        image_file = request.files['image']
        
        if image_file.filename == '':
            return jsonify({
                'success': False,
                'message': '没有选择文件'
            }), 400
        
        # 检查文件类型
        allowed_extensions = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
        if '.' not in image_file.filename or \
           image_file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
            return jsonify({
                'success': False,
                'message': '不支持的文件格式，请上传图片文件（PNG、JPG、JPEG、GIF、BMP）'
            }), 400
        
        # 读取图片内容
        image_bytes = image_file.read()
        
        # 检查图片大小（限制为5MB）
        if len(image_bytes) > 5 * 1024 * 1024:
            return jsonify({
                'success': False,
                'message': '图片文件过大，请上传小于5MB的图片'
            }), 400
        
        # 尝试使用PIL验证图片
        try:
            from PIL import Image
            image = Image.open(BytesIO(image_bytes))
            image.verify()  # 验证图片完整性
        except Exception as e:
            return jsonify({
                'success': False,
                'message': f'图片文件损坏或格式不正确: {str(e)}'
            }), 400
        
        # 转换为base64
        base64_image = base64.b64encode(image_bytes).decode('utf-8')
        
        # 调用API分析图片
        if client and OPENAI_API_KEY:
            result = call_vision_api(base64_image, image_file.filename)
        else:
            result = get_demo_image_analysis(image_file.filename)
        
        return jsonify(result)
        
    except Exception as e:
        print(f"图片分析错误: {e}")
        return jsonify({
            'success': False,
            'message': str(e)
        }), 500


def is_vision_model(model_name):
    """检查模型是否支持视觉功能"""
    if not model_name:
        return False
    model_lower = model_name.lower()
    for vm in VISION_MODELS:
        if vm in model_lower:
            return True
    return False


def call_vision_api(base64_image, filename):
    """调用视觉模型分析图片"""
    if not client or not OPENAI_API_KEY:
        print("OpenAI客户端未初始化，使用演示模式")
        return get_demo_image_analysis(filename)
    
    # 确定要使用的视觉模型
    use_vision_model = None
    
    # 首先检查配置的VISION_MODEL是否支持视觉
    if VISION_MODEL and is_vision_model(VISION_MODEL):
        use_vision_model = VISION_MODEL
        print(f"使用配置的视觉模型: {use_vision_model}")
    # 然后检查默认的MODEL是否支持视觉
    elif MODEL and is_vision_model(MODEL):
        use_vision_model = MODEL
        print(f"使用默认模型（支持视觉）: {use_vision_model}")
    else:
        # 没有支持视觉的模型，使用演示模式
        print(f"警告: 当前配置的模型不支持视觉功能")
        print(f"  - 普通模型: {MODEL}")
        print(f"  - 视觉模型: {VISION_MODEL}")
        print("请在.env文件中配置支持视觉的模型（如gpt-4o），或使用演示模式")
        return get_demo_image_analysis(filename)
    
    try:
        # 构建消息，包含图片
        messages = [
            {
                "role": "system",
                "content": "你是一位专业的营养师和食品专家。请分析图片中的食物，识别食物种类，判断其健康程度，并估算其营养价值（热量、蛋白质、碳水化合物、脂肪等）。请始终用中文回答。"
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": """请分析这张图片中的食物，按以下JSON格式返回分析结果：
{
    "food_name": "识别到的食物名称",
    "food_category": "食物类别（如：主食、肉类、蔬菜、水果、甜点、饮料等）",
    "health_rating": "健康程度评分（1-10分，10分最健康）",
    "health_assessment": "健康程度的详细评价，说明为什么健康或不健康",
    "nutrition_info": {
        "estimated_calories": "估算的热量（单位：大卡/100克或每份）",
        "protein": "蛋白质含量（单位：克/100克或每份）",
        "carbohydrates": "碳水化合物含量（单位：克/100克或每份）",
        "fat": "脂肪含量（单位：克/100克或每份）",
        "fiber": "膳食纤维含量（单位：克/100克或每份）",
        "sugar": "糖分含量（单位：克/100克或每份）"
    },
    "key_nutrients": ["主要营养素列表"],
    "recommendations": "关于这种食物的食用建议，如：适合什么人群、食用量建议、搭配建议等",
    "warnings": "需要注意的事项，如：过敏风险、不适合人群等"
}

请确保返回的是有效的JSON格式，不要包含任何其他文字。"""
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": f"data:image/jpeg;base64,{base64_image}"
                        }
                    }
                ]
            }
        ]
        
        print(f"正在调用视觉模型 {use_vision_model} 分析图片...")
        response = client.chat.completions.create(
            model=use_vision_model,
            messages=messages,
            temperature=0.5,
            max_tokens=2000
        )
        
        result = response.choices[0].message.content
        
        # 提取JSON
        json_start = result.find('{')
        json_end = result.rfind('}') + 1
        if json_start != -1 and json_end > json_start:
            result = result[json_start:json_end]
        
        analysis = json.loads(result)
        
        print("图片分析成功")
        return {
            "success": True,
            "analysis": analysis
        }
        
    except Exception as e:
        print(f"视觉API调用错误: {e}，使用演示模式")
        return get_demo_image_analysis(filename)


def get_demo_image_analysis(filename):
    """生成演示图片分析结果"""
    # 根据文件名猜测食物类型
    filename_lower = filename.lower()
    
    demo_analyses = {
        # 水果类
        "apple": {
            "food_name": "苹果",
            "food_category": "水果",
            "health_rating": 9,
            "health_assessment": "苹果是非常健康的水果，富含膳食纤维、维生素C和多种抗氧化物质。热量低，营养密度高，适合各类人群食用。",
            "nutrition_info": {
                "estimated_calories": "约52大卡/100克",
                "protein": "约0.3克/100克",
                "carbohydrates": "约14克/100克",
                "fat": "约0.2克/100克",
                "fiber": "约2.4克/100克",
                "sugar": "约10克/100克"
            },
            "key_nutrients": ["膳食纤维", "维生素C", "钾", "抗氧化物质", "果胶"],
            "recommendations": "建议每天食用1-2个苹果，可以作为早餐、加餐或餐后水果。带皮食用可获得更多膳食纤维和抗氧化物质。适合糖尿病患者适量食用（需计入总碳水化合物）。",
            "warnings": "苹果籽含有微量氰化物，建议不要食用。对苹果过敏者应避免食用。"
        },
        "banana": {
            "food_name": "香蕉",
            "food_category": "水果",
            "health_rating": 8,
            "health_assessment": "香蕉是营养丰富的水果，富含钾、维生素B6和膳食纤维。热量适中，升糖指数中等，是很好的能量来源。",
            "nutrition_info": {
                "estimated_calories": "约89大卡/100克",
                "protein": "约1.1克/100克",
                "carbohydrates": "约23克/100克",
                "fat": "约0.3克/100克",
                "fiber": "约2.6克/100克",
                "sugar": "约12克/100克"
            },
            "key_nutrients": ["钾", "维生素B6", "维生素C", "膳食纤维", "镁"],
            "recommendations": "香蕉是运动前后的理想能量来源。成熟的香蕉更容易消化。建议每天食用1-2根。",
            "warnings": "糖尿病患者需注意控制食用量，因为香蕉含糖量较高。未成熟的香蕉含有较多抗性淀粉，可能引起肠胃不适。"
        },
        # 蔬菜类
        "broccoli": {
            "food_name": "西兰花",
            "food_category": "蔬菜",
            "health_rating": 10,
            "health_assessment": "西兰花是营养密度极高的蔬菜，富含维生素C、维生素K、叶酸和多种抗癌物质。热量极低，是健康饮食的绝佳选择。",
            "nutrition_info": {
                "estimated_calories": "约34大卡/100克",
                "protein": "约2.8克/100克",
                "carbohydrates": "约7克/100克",
                "fat": "约0.4克/100克",
                "fiber": "约2.6克/100克",
                "sugar": "约1.7克/100克"
            },
            "key_nutrients": ["维生素C", "维生素K", "叶酸", "膳食纤维", "硫代葡萄糖苷", "抗氧化物质"],
            "recommendations": "建议每周食用3-5次西兰花。烹饪方式建议清蒸或快炒，避免长时间煮制以保留营养。可以搭配大蒜、橄榄油等增强风味和营养价值。",
            "warnings": "甲状腺功能低下者应适量食用，因为西兰花含有致甲状腺肿物质。对十字花科蔬菜过敏者应避免食用。"
        },
        "spinach": {
            "food_name": "菠菜",
            "food_category": "蔬菜",
            "health_rating": 9,
            "health_assessment": "菠菜是营养丰富的绿叶蔬菜，富含铁、钙、叶酸、维生素A和维生素K。热量低，营养密度高，对眼睛健康和骨骼健康有益。",
            "nutrition_info": {
                "estimated_calories": "约23大卡/100克",
                "protein": "约2.9克/100克",
                "carbohydrates": "约3.6克/100克",
                "fat": "约0.4克/100克",
                "fiber": "约2.2克/100克",
                "sugar": "约0.4克/100克"
            },
            "key_nutrients": ["铁", "钙", "叶酸", "维生素A", "维生素K", "维生素C", "镁"],
            "recommendations": "建议经常食用菠菜，可以做沙拉、炒菜、煮汤等。与富含维生素C的食物（如番茄、柠檬）一起食用，可以提高铁的吸收率。",
            "warnings": "菠菜含有草酸，肾结石患者应适量食用。建议烹饪前焯水以减少草酸含量。服用血液稀释药物者应咨询医生后食用。"
        },
        # 肉类
        "chicken": {
            "food_name": "鸡胸肉",
            "food_category": "肉类",
            "health_rating": 8,
            "health_assessment": "鸡胸肉是优质蛋白质的极佳来源，脂肪含量低，尤其是饱和脂肪。适合需要控制体重或增肌的人群。",
            "nutrition_info": {
                "estimated_calories": "约165大卡/100克（生）",
                "protein": "约31克/100克",
                "carbohydrates": "约0克/100克",
                "fat": "约3.6克/100克",
                "fiber": "约0克/100克",
                "sugar": "约0克/100克"
            },
            "key_nutrients": ["优质蛋白质", "维生素B6", "烟酸", "磷", "硒"],
            "recommendations": "鸡胸肉是健身人士的理想选择。建议采用烤、蒸、煮等健康烹饪方式，避免油炸。每餐建议食用100-150克。",
            "warnings": "鸡肉可能携带沙门氏菌，建议充分烹饪至中心温度达到75°C以上。购买时选择新鲜或冷冻的优质鸡肉。"
        },
        "fish": {
            "food_name": "三文鱼/深海鱼",
            "food_category": "海鲜/肉类",
            "health_rating": 9,
            "health_assessment": "深海鱼类如三文鱼富含Omega-3脂肪酸，对心血管健康、大脑健康和抗炎都非常有益。是优质蛋白质的重要来源。",
            "nutrition_info": {
                "estimated_calories": "约208大卡/100克",
                "protein": "约20克/100克",
                "carbohydrates": "约0克/100克",
                "fat": "约13克/100克",
                "fiber": "约0克/100克",
                "sugar": "约0克/100克"
            },
            "key_nutrients": ["Omega-3脂肪酸", "优质蛋白质", "维生素D", "维生素B12", "硒", "钾"],
            "recommendations": "建议每周食用2-3次深海鱼类，每次约100克。烹饪方式推荐清蒸、烤制或生吃（确保新鲜）。",
            "warnings": "孕妇和哺乳期妇女应避免食用大型掠食性鱼类（如鲨鱼、剑鱼），因为可能含汞量较高。对海鲜过敏者应避免食用。"
        },
        # 主食类
        "rice": {
            "food_name": "米饭",
            "food_category": "主食",
            "health_rating": 6,
            "health_assessment": "白米饭是主要的能量来源，但精制程度高，膳食纤维和营养素流失较多。升糖指数较高，过量食用可能影响血糖控制。",
            "nutrition_info": {
                "estimated_calories": "约130大卡/100克（煮熟）",
                "protein": "约2.7克/100克",
                "carbohydrates": "约28克/100克",
                "fat": "约0.3克/100克",
                "fiber": "约0.4克/100克",
                "sugar": "约0克/100克"
            },
            "key_nutrients": ["碳水化合物", "B族维生素", "少量矿物质"],
            "recommendations": "建议将部分白米替换为糙米、全麦或其他全谷物。每餐建议食用量控制在1-2小碗（约150-300克熟重）。搭配蔬菜和蛋白质一起食用可以降低升糖反应。",
            "warnings": "糖尿病患者应严格控制白米饭的食用量。建议选择低GI（升糖指数）的主食替代或搭配食用。"
        },
        # 甜点/快餐类
        "burger": {
            "food_name": "汉堡",
            "food_category": "快餐/加工食品",
            "health_rating": 3,
            "health_assessment": "汉堡通常热量高、脂肪含量高（尤其是饱和脂肪和反式脂肪）、钠含量高，而膳食纤维、维生素和矿物质含量较低。经常食用可能增加肥胖、心血管疾病等风险。",
            "nutrition_info": {
                "estimated_calories": "约500-800大卡/个",
                "protein": "约20-30克/个",
                "carbohydrates": "约40-60克/个",
                "fat": "约25-45克/个",
                "fiber": "约2-5克/个",
                "sugar": "约5-10克/个"
            },
            "key_nutrients": ["蛋白质", "铁", "但热量和脂肪过高"],
            "recommendations": "汉堡属于高热量快餐，建议尽量减少食用频率（每月不超过2-3次）。如果食用，可以选择去掉部分酱料、搭配蔬菜沙拉、去掉一片面包来降低热量。",
            "warnings": "汉堡通常含有高钠、高脂肪，高血压、高血脂、心血管疾病患者应特别注意。儿童和青少年应避免经常食用。"
        },
        "fries": {
            "food_name": "薯条",
            "food_category": "快餐/零食",
            "health_rating": 2,
            "health_assessment": "薯条经过高温油炸，热量极高，含有大量脂肪（可能是反式脂肪），并且在高温油炸过程中可能产生有害物质（如丙烯酰胺）。营养价值低，属于典型的垃圾食品。",
            "nutrition_info": {
                "estimated_calories": "约312大卡/100克",
                "protein": "约3.4克/100克",
                "carbohydrates": "约42克/100克",
                "fat": "约15克/100克",
                "fiber": "约3.8克/100克",
                "sugar": "约0.3克/100克"
            },
            "key_nutrients": ["碳水化合物", "少量钾"],
            "recommendations": "建议尽量避免食用薯条。如果想吃土豆，可以选择烤土豆、蒸土豆或煮土豆等健康烹饪方式。",
            "warnings": "高温油炸的薯条可能含有致癌物质丙烯酰胺。经常食用会显著增加肥胖、心血管疾病、糖尿病等慢性疾病的风险。"
        }
    }
    
    # 默认分析
    default_analysis = {
        "food_name": "未明确识别的食物",
        "food_category": "混合食物/未分类",
        "health_rating": 5,
        "health_assessment": "由于图片分析功能在演示模式下运行，无法准确识别具体食物。请确保上传清晰的食物图片，并配置支持视觉识别的AI模型以获得准确的分析结果。",
        "nutrition_info": {
            "estimated_calories": "无法估算",
            "protein": "无法估算",
            "carbohydrates": "无法估算",
            "fat": "无法估算",
            "fiber": "无法估算",
            "sugar": "无法估算"
        },
        "key_nutrients": ["无法识别"],
        "recommendations": "建议使用支持视觉识别的AI模型（如GPT-4o）以获得准确的食物识别和营养分析。",
        "warnings": "演示模式下的分析仅供参考，不构成专业建议。"
    }
    
    # 尝试匹配关键词
    for keyword, analysis in demo_analyses.items():
        if keyword in filename_lower:
            return {
                "success": True,
                "analysis": analysis
            }
    
    return {
        "success": True,
        "analysis": default_analysis
    }


if __name__ == '__main__':
    print("=" * 50)
    print("智能营养分析系统启动中...")
    print("=" * 50)
    if OPENAI_API_KEY and client:
        print("OpenAI API密钥已配置，将使用真实AI分析")
        print(f"  - 文本分析模型: {MODEL}")
        print(f"  - 图片分析模型: {VISION_MODEL}")
        if is_vision_model(VISION_MODEL):
            print("  ✓ 图片分析模型已配置，支持食物图片识别")
        else:
            print("  ⚠ 图片分析模型不支持视觉功能，图片识别将使用演示模式")
            print("    请在.env文件中配置 OPENAI_VISION_MODEL=gpt-4o 以启用真实图片分析")
    else:
        print("演示模式 - 未配置OpenAI API密钥")
        print("   如需使用真实AI分析，请在.env文件中配置：")
        print("   - OPENAI_API_KEY=your_api_key")
        print("   - OPENAI_VISION_MODEL=gpt-4o (用于图片识别)")
    print("服务器地址: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
