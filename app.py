import os
import json
from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.urandom(24)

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


if __name__ == '__main__':
    print("=" * 50)
    print("智能营养分析系统启动中...")
    print("=" * 50)
    if OPENAI_API_KEY and client:
        print("OpenAI API密钥已配置，将使用真实AI分析")
    else:
        print("演示模式 - 未配置OpenAI API密钥")
        print("   如需使用真实AI分析，请在.env文件中配置OPENAI_API_KEY")
    print("服务器地址: http://localhost:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
