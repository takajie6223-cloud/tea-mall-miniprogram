# -*- coding: utf-8 -*-
"""种子数据:六茶类 12 款茶 / 规格 / 优惠券 / 茶知识文章 / 示例评价。可反复执行(先清后灌)。

用法: python ../tools/seed.py   (cwd=backend,用法律项目同款 venv 即可)
"""
import json
import sys
import uuid
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.db import conn, init_db  # noqa: E402


def nid():
    return uuid.uuid4().hex


CATEGORIES = [
    # slug, 名称, 英文, 简介, 代表图
    ("green", "绿茶", "GREEN TEA", "不发酵 · 鲜爽如春", "/static/img/cat_green.jpg"),
    ("black", "红茶", "BLACK TEA", "全发酵 · 温润蜜甜", "/static/img/cat_black.jpg"),
    ("oolong", "乌龙", "OOLONG", "半发酵 · 高香岩韵", "/static/img/cat_oolong.jpg"),
    ("puer", "普洱", "PUERH", "后发酵 · 越陈越香", "/static/img/cat_puer.jpg"),
    ("white", "白茶", "WHITE TEA", "微发酵 · 天然晾晒", "/static/img/cat_white.jpg"),
    ("flower", "花茶", "BLOOM TEA", "以花入茶 · 香气袭人", "/static/img/cat_flower.jpg"),
]

# name, subtitle, origin, season, ferment(0-100), price, original_price, stock, sales, tags, story, brew, image, specs[(规格,加价,库存)], cat_slug
GOODS = [
    ("西湖龙井·明前特级", "豆花香·一芽一叶", "杭州·西湖", "清明前", 2, 268, 328, 60, 412,
     ["明前", "核心产区", "手炒"],
     "狮峰山下清明前的一手嫩芽,摊青、杀青、辉锅全凭茶师一双手。豆花香气落进杯底,第二泡比第一泡更甜。",
     {"water": "85℃", "tool": "玻璃杯", "method": "下投法,先水后茶", "time": "90 秒"}, "g01.jpg",
     [("罐装 50g", 0, 30), ("罐装 100g", 218, 20), ("礼盒 250g", 568, 8)], "green"),
    ("碧螺春·洞庭山", "果香花果香·满披白毫", "苏州·太湖", "谷雨前", 2, 198, 238, 80, 267,
     ["太湖果间", "白毫", "嫩毫"],
     "茶树与枇杷、杨梅间种,果香沁进茶叶里。干茶卷曲如螺,投入杯中即见白云翻舞。",
     {"water": "80℃", "tool": "玻璃杯", "method": "上投法,先水后茶", "time": "60 秒"}, "g02.jpg",
     [("罐装 50g", 0, 40), ("罐装 100g", 158, 25)], "green"),
    ("正山小种·野韵", "松烟香·桂圆汤", "武夷山·桐木关", "秋季", 95, 228, 268, 70, 321,
     ["桐木关", "松烟熏", "桂圆甜"],
     "桐木关海拔一千二百米的山场,以马尾松明火熏焙,汤色橙红,入口是桂圆干般的甜。",
     {"water": "95℃", "tool": "白瓷盖碗", "method": "快出汤,前三泡 5 秒", "time": "5-10 秒"}, "g03.jpg",
     [("罐装 50g", 0, 35), ("罐装 100g", 188, 20), ("礼盒 200g", 408, 10)], "black"),
    ("滇红·工夫金芽", "薯香蜜香·金毫披露", "临沧·凤庆", "惊蛰后", 92, 128, 158, 120, 508,
     ["云南大叶种", "金芽", "口粮茶"],
     "凤庆大叶种的芽头,茸毫金灿灿铺满茶则。滋味浓强,加牛乳就是一杯好茶底。",
     {"water": "90℃", "tool": "白瓷盖碗", "method": "沿杯壁注水,免闷", "time": "3-5 秒"}, "g04.jpg",
     [("罐装 100g", 0, 60), ("罐装 250g", 148, 30)], "black"),
    ("安溪铁观音·清香型", "兰花香·观音韵", "泉州·安溪", "秋茶", 45, 158, 188, 90, 366,
     ["秋香", "兰花香", "七泡有余香"],
     "安溪县感德的秋茶,摇青到位,兰花香气高扬。一碗喉吻润,七泡还留香。",
     {"water": "100℃", "tool": "紫砂/盖碗", "method": "首泡 10 秒醒茶", "time": "10-20 秒"}, "g05.jpg",
     [("泡袋 8g×10", 0, 45), ("泡袋 8g×20", 138, 20)], "oolong"),
    ("武夷大红袍·中足火", "米浆香·岩骨花香", "武夷山·岩上", "秋季", 65, 288, 348, 50, 234,
     ["正岩", "中足火", "岩韵"],
     "岩上岩下的距离,就是米浆汤感与薄汤的距离。足火褪去后的第三个月,是它最好的时候。",
     {"water": "100℃", "tool": "白瓷盖碗", "method": "高冲激香,刮沫淋盖", "time": "8-15 秒"}, "g06.jpg",
     [("泡袋 8g×10", 0, 25), ("泡袋 8g×24", 268, 12)], "oolong"),
    ("易武古树生普·春茶", "柔汤·回韵绵长", "版纳·易武", "春茶", 8, 328, 398, 40, 178,
     ["古树", "春料", "可藏"],
     "易武茶水柔而不薄,咽下去半小时喉间还甜着。压成一饼,交给时间慢慢发酵。",
     {"water": "100℃", "tool": "盖碗/紫砂壶", "method": "撬茶 7g,润茶一遍", "time": "5-8 秒"}, "g07.jpg",
     [("茶样 25g", 0, 20), ("茶饼 357g", 988, 6)], "puer"),
    ("下关沱茶·壹枝春", "烟香·刚烈回甘", "大理·下关", "拼配", 10, 98, 118, 150, 445,
     ["沱茶", "烟香", "口粮"],
     "碗投状的小沱,松烟味霸道,汤感却干净。老茶客的一日之计,从砸半颗沱开始。",
     {"water": "100℃", "tool": "紫砂壶", "method": "撬半颗约 6g", "time": "10 秒"}, "g08.jpg",
     [("沱茶 100g×3", 0, 80), ("整箱 100g×10", 388, 15)], "puer"),
    ("福鼎白毫银针", "毫香·如雪落水", "宁德·福鼎", "清明前", 5, 238, 278, 60, 289,
     ["头采", "全芽", "日晒"],
     "只有肥壮单芽,日光萎凋不炒不揉。第一泡水从芽尖淌过,毫香像春雪初融。",
     {"water": "90℃", "tool": "玻璃杯/盖碗", "method": "芽头朝下投", "time": "10 秒"}, "g09.jpg",
     [("罐装 50g", 0, 30), ("罐装 100g", 208, 15)], "white"),
    ("寿眉·三年陈茶饼", "枣香·可以煮饮", "宁德·福鼎", "2022 年", 15, 118, 138, 100, 356,
     ["陈年", "枣香", "宜煮"],
     "存足三年的粗枝大叶,青涩退尽,熬出红枣汤般的甜。冬天围着炉子煮一壶,满屋枣香。",
     {"water": "100℃", "tool": "煮茶壶", "method": "壶煮 4g 出琥珀色", "time": "煮 3 分钟"}, "g10.jpg",
     [("茶饼 300g", 0, 50), ("茶样 15g×4", 88, 30)], "white"),
    ("茉莉花茶·雪毫特级", "七窨茉莉·见茶不见花", "梧州·横县", "伏天", 6, 88, 108, 200, 612,
     ["七窨", "茶引花香", "口粮"],
     "伏天夜里茉莉开,茶坯趁香翻拌,如此七次。成品不见一朵花,开水一冲,满杯都是夏夜的花田。",
     {"water": "90℃", "tool": "玻璃杯/盖碗", "method": "留根泡,喝至三分之一续水", "time": "30 秒"}, "g11.jpg",
     [("罐装 100g", 0, 100), ("罐装 250g", 98, 50), ("礼盒装", 168, 20)], "flower"),
    ("玫瑰墨红龙珠", "一朵一珠·甜香绕齿", "昆明·安宁", "花期", 90, 108, 128, 120, 198,
     ["手搓", "一朵一泡", "养颜"],
     "平阴重瓣玫瑰的清晨带露采摘,与滇红茶一起手搓成珠。一颗一泡,看它在杯中缓缓舒成一朵花。",
     {"water": "95℃", "tool": "玻璃杯", "method": "一颗一泡,静观舒展", "time": "60 秒"}, "g12.jpg",
     [("罐装 20 颗", 0, 60), ("罐装 40 颗", 98, 30)], "flower"),
]

COUPONS = [
    ("新人见面礼", 99, 20, 30, 200),
    ("满 199 减 50", 199, 50, 30, 100),
    ("春茶节·满 399 减 100", 399, 100, 45, 50),
]

ARTICLES = [
    ("泡茶水温对照表:别再用沸水烫绿茶了", "茶技", "水温差 10 度,一杯茶就是两种性格。", "cat_oolong.jpg",
     """## 为什么水温要紧\n\n水温决定茶多酚和咖啡碱的析出速度。沸水冲绿茶,苦涩物质倾巢而出,鲜爽味反而被盖住。\n\n## 六大茶类水温速查\n\n| 茶类 | 建议水温 | 依据 |\n| --- | --- | --- |\n| 绿茶(嫩芽) | 80-85℃ | 芽叶嫩,沸水烫熟会闷黄 |\n| 白茶(银针) | 90℃ | 毫香怕高温驱散 |\n| 花茶 | 90℃ | 花香 volatile,高温即散 |\n| 红茶 | 90-95℃ | 大叶种耐泡,高温出甜 |\n| 乌龙 | 100℃ | 香气高沸点物质多,必须沸 |\n| 普洱 | 100℃ | 紧压茶要沸水撬开滋味 |\n\n## 没有温度计怎么办\n\n- 沸水倒进公道杯,约降 10℃\n- 再倒进品茗杯,又降 5-8℃\n- 水壶开盖静置 3 分钟,约 90℃\n\n> 记住一条:嫩茶怕烫,老茶爱烫。"""),
    ("存茶三句话:避光、防潮、远离烟火", "藏茶", "家庭存茶不必买茶仓,先做到三条底线。", "cat_puer.jpg",
     """## 茶最怕什么\n\n光照、湿气、异味。茶叶是多孔结构,吸味能力堪比活性炭。\n\n## 家庭存茶方案\n\n### 绿茶/清香乌龙\n\n密封铝箔袋,挤出空气,**冰箱冷冻层**(-18℃)可存一年。取出后放至回温再开袋,否则表面凝水。\n\n### 红茶/花茶\n\n锡罐或陶瓷罐,阴凉抽屉里,三个月内喝完。\n\n### 普洱/白茶\n\n想长期转化的:纸箱 + 离地离墙 + 湿度 50-70%。别用密封罐,后发酵需要微量氧气;也别放书房,书味、樟脑味都是致命的。\n\n## 一个反面案例\n\n把寿眉和普洱茶饼放进同一个柜子,三个月后白茶有了樟脑味,普洱有了枣香混书墨味。两败俱伤。"""),
    ("发酵度是什么:从一片叶子的呼吸说起", "茶理", "六大茶类的分野,其实是一道工艺题。", "cat_white.jpg",
     """## 茶不分类目,只看工艺\n\n按发酵程度排序:\n\n- **绿茶 0%**:杀青钝化酶,把春天定格在绿色\n- **白茶 5-10%**:只萎凋不炒揉,酶在日光下慢慢工作\n- **黄茶 10-20%**:多一道「闷黄」\n- **乌龙 30-70%**:摇青让叶缘摩擦破损,局部发酵\n- **红茶 80-95%**:全发酵,茶黄素带来金圈\n- **黑茶/普洱 后发酵**:微生物长期参与,越陈越香\n\n## 为什么「发酵」打了引号\n\n茶类的「发酵」多数指**酶促氧化**,而非微生物发酵(黑茶除外)。英文里叫 oxidation 更准确。\n\n## 口感速记\n\n发酵度越低越鲜爽,越高越甜醇。想喝「春天的青草味」选绿茶,想喝「熟果蜜甜」选红茶。"""),
    ("盖碗泡茶入门:三指法与刮沫淋盖", "茶技", "一只白瓷盖碗,泡遍六大茶类。", "g05.jpg",
     """## 为什么先学盖碗\n\n不吸味、出汤快、看得见底,是检验一款茶本来面目的标准器。\n\n## 持碗三指法\n\n- 拇指、中指扣住碗沿两侧\n- 食指抵住碗钮\n- 手腕向内倾斜 30-45 度,把出水缝留大一点,就不烫手\n\n## 完整流程\n\n1. **温碗**:沸水烫过碗与公道杯\n2. **投茶**:7g 左右,铺满碗底\n3. **润茶**:注水即出(普洱、乌龙需要;细嫩绿茶省略)\n4. **冲泡**:高冲让茶叶翻滚\n5. **刮沫**:碗盖沿水面轻刮一圈\n6. **出汤**:倾斜碗身,拇指压盖留缝,水尽而不留根\n\n> 出汤「留根」会让下一泡浓淡失衡。练到滴水不漏,你就出师了。"""),
    ("明前与雨前:春茶里的一笔时间账", "茶市", "早采七天是个宝,晚采七天是根草?", "g01.jpg",
     """## 节气就是价签\n\n「明前茶」指清明(4 月 5 日前)采摘,芽叶最小、产量最低、氨基酸最高;\n「雨前茶」谷雨前采,叶片稍长,滋味更浓,价格约为明前的一半。\n\n## 风味对比\n\n| | 明前 | 雨前 |\n| --- | --- | --- |\n| 鲜度 | 极高 | 高 |\n| 浓度 | 淡 | 足 |\n| 耐泡 | 3 泡 | 5 泡 |\n| 价格 | 高 | 亲民 |\n\n## 掌柜建议\n\n自己喝,雨前性价比更实在;送礼讲究,明前头采更有谈资。不必迷信「越早越好」——过了谷雨,气温上来,茶味反而浓了。"""),
]

REVIEWS = [  # (goods name, nickname, stars, content, days_ago)
    ("西湖龙井·明前特级", "山茶居士", 5, "汤色清亮,豆花香很明显,叶底一根是一根。去年也在这买的,明前还是那个味。", 3),
    ("西湖龙井·明前特级", "阿岩", 4, "鲜是真鲜,就是不太敢闷,一闷就苦。85 度水温沿杯壁倒,很好。", 12),
    ("正山小种·野韵", "桂圆控", 5, "松烟味比想象中温和,回口是桂圆甜,冬天喝胃里暖暖的。", 6),
    ("安溪铁观音·清香型", "乌龙脑残粉", 5, "兰花香冲鼻,第五泡还有味。秋茶确实比春茶香。", 9),
    ("茉莉花茶·雪毫特级", "老北京茶叶罐", 5, "七窨不是白叫的,一冲满屋香。我妈喝了三十年的味道回来了。", 4),
    ("寿眉·三年陈茶饼", "围炉煮茶", 5, "煮了三分钟,红枣汤色,甜到心里。这个价买不了吃亏。", 15),
    ("易武古树生普·春茶", "藏茶阁主", 4, "茶样先试的,回甘很绵长。已入一饼,存两年再来说话。", 20),
    ("碧螺春·洞庭山", "太湖边的船", 5, "上投法看着白毫慢慢落下去,好看得舍不得喝。", 8),
    ("滇红·工夫金芽", "奶茶自造厂", 4, "做茶底加牛乳绝了,浓强不涩。单泡有点小苦,出汤快点就好。", 11),
]

TEA_GUEST = ("teaguest", "dev-guest", "茶客小满")  # openid 与 dev 游客登录一致,预置数据即挂当前登录用户


def seed():
    init_db()
    db = conn()
    for t in ("reviews", "user_coupons", "coupons", "articles", "favorites", "cart_items",
              "order_items", "orders", "addresses", "goods_specs", "goods",
              "categories", "users"):
        try:
            db.execute(f"DELETE FROM {t}")
        except Exception:
            pass
    now = __import__("datetime").datetime.now()

    cat_ids = {}
    for i, (slug, name, en, intro, image) in enumerate(CATEGORIES):
        cid = i + 1
        cat_ids[slug] = cid
        db.execute("INSERT INTO categories(id,slug,name,en,intro,image,sort) VALUES(?,?,?,?,?,?,?)",
                   (cid, slug, name, en, intro, image, i + 1))

    goods_ids = {}
    for row in GOODS:
        (name, subtitle, origin, season, ferment, price, orig, stock, sales,
         tags, story, brew, image, specs, cat) = row
        gid = nid()
        goods_ids[name] = gid
        db.execute(
            "INSERT INTO goods(id,cat_id,name,subtitle,origin,season,ferment,price,original_price,"
            "stock,sales,tags,story,brew,image,created_at) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (gid, cat_ids[cat], name, subtitle, origin, season, ferment, price, orig,
             stock, sales, json.dumps(tags, ensure_ascii=False), story,
             json.dumps(brew, ensure_ascii=False), "/static/img/" + image,
             (now - __import__("datetime").timedelta(days=sales % 30)).strftime("%Y-%m-%d %H:%M:%S")))
        base = price
        for spec_name, delta, spec_stock in specs:
            db.execute("INSERT INTO goods_specs(id,goods_id,name,price,stock) VALUES(?,?,?,?,?)",
                       (nid(), gid, spec_name, base + delta, spec_stock))

    db.execute("INSERT INTO users(id,openid,nickname) VALUES(?,?,?)", TEA_GUEST)
    guest = TEA_GUEST[0]
    for title, threshold, discount, days, total in COUPONS:
        db.execute("INSERT INTO coupons(id,title,threshold,discount,valid_days,total) VALUES(?,?,?,?,?,?)",
                   (nid(), title, threshold, discount, days, total))
    db.execute(
        "INSERT INTO user_coupons(id,user_id,coupon_id) SELECT ?,?,id FROM coupons WHERE threshold=99",
        (nid(), guest))
    db.execute(
        "INSERT INTO addresses(id,user_id,name,phone,province,city,district,detail,is_default) "
        "VALUES(?,?,?,?,?,?,?,?,?)",
        (nid(), guest, "沈辞秋", "13800001234", "浙江省", "杭州市", "西湖区",
         "龙井路 108 号 茶山小院 3 号楼 201", 1))

    import hashlib
    for title, tag, summary, cover, body in ARTICLES:
        aid = "art" + hashlib.md5(title.encode()).hexdigest()[:8]
        db.execute(
            "INSERT INTO articles(id,title,tag,summary,cover,body,created_at) VALUES(?,?,?,?,?,?,?)",
            (aid, title, tag, summary, "/static/img/" + cover, body,
             (now - __import__("datetime").timedelta(days=hash(title) % 60 + 1)).strftime("%Y-%m-%d %H:%M:%S")))

    for gname, nick, stars, content, days in REVIEWS:
        db.execute(
            "INSERT INTO reviews(id,goods_id,user_id,nickname,stars,content,created_at) "
            "VALUES(?,?,?,?,?,?,?)",
            (nid(), goods_ids[gname], guest, nick, stars, content,
             (now - __import__("datetime").timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")))

    # 收藏/购物车各放几件,让体验版一进「藏茶/茶篮」就有内容
    favs = ["正山小种·野韵", "茉莉花茶·雪毫特级"]
    for fn in favs:
        db.execute("INSERT OR IGNORE INTO favorites(user_id,goods_id) VALUES(?,?)", (guest, goods_ids[fn]))
    cart_rows = [("安溪铁观音·清香型", "泡袋 8g×10", 2), ("寿眉·三年陈茶饼", "茶饼 300g", 1)]
    for gn, sn, qty in cart_rows:
        sid = db.execute("SELECT id FROM goods_specs WHERE goods_id=? AND name=?",
                         (goods_ids[gn], sn)).fetchone()["id"]
        db.execute("INSERT INTO cart_items(id,user_id,goods_id,spec_id,qty) VALUES(?,?,?,?,?)",
                   (nid(), guest, goods_ids[gn], sid, qty))

    db.commit()
    print(f"seed ok: {len(CATEGORIES)} 分类 / {len(GOODS)} 茶品 / {len(ARTICLES)} 文章 / {len(REVIEWS)} 评价")


if __name__ == "__main__":
    seed()
