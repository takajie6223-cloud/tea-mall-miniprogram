# 一叶春秋 · 国风茶叶商城小程序

一体化自托管国风茶叶商城：uni-app(Vue3) 小程序前端 + FastAPI 后端 + SQLite，全程本地局域网运行，无需公网服务器。

纯插画国风视觉：宣纸底纹、茶绿/朱砂/鎏金配色、竖排标题、印章按钮，覆盖浏览、搜索、收藏、茶篮、下单、优惠券、物流轨迹、茶文资讯、评价等 18 个页面。

## 目录结构

```
茶叶商城小程序/
├── backend/            FastAPI 后端
│   ├── app/            路由(auth/goods/fav/cart/address/coupon/order/content)、鉴权、物流模拟
│   ├── data/tea.db     SQLite（WAL 模式，自动建表）
│   ├── config.json     端口 9200 / jwtSecret / 微信 appid+secret（留空=游客模式）
│   └── requirements.txt
├── miniprogram/        uni-app Vue3 前端
│   ├── src/pages/      18 个页面（茶铺/茶市/搜索/商品/茶篮/藏茶/我的/结算/订单/物流/地址/券/资讯/评价/关于）
│   ├── src/styles/vars.css   国风设计系统（CSS 变量 + 通用类）
│   └── dist/build/mp-weixin  微信开发者工具导入这个目录
├── tools/
│   ├── seed.py         演示数据（6 分类 12 茶品 3 券 5 文章 9 评价，可重复执行）
│   ├── api_test.sh     15 步接口回归（全过打印 ALL_PASS）
│   └── compress_images.py  插画压缩（414KB，保小程序包 <2MB）
└── docs/screenshots/   H5 实机截图
```

## 一、启动后端

```bash
# 1. 准备 Python 环境（一次性）
cd backend
python -m venv .venv
.venv/Scripts/pip install -r requirements.txt    # Windows；macOS/Linux 用 .venv/bin/pip
cp config.example.json config.json               # 并把 jwtSecret 换成自己的随机串

PY=.venv/Scripts/python                          # Windows

# 2. 灌演示数据（可重复执行，会清空重建）
"$PY" ../tools/seed.py

# 3. 启动服务（监听 0.0.0.0:9200）
"$PY" -m uvicorn app.main:app --host 0.0.0.0 --port 9200

# 4. 冒烟：应返回 {"ok":true}
curl http://127.0.0.1:9200/api/health
```

首次上真机需管理员放行防火墙端口：

```
netsh advfirewall firewall add rule name="tea-mp-backend-9200" dir=in action=allow protocol=TCP localport=9200
```

## 二、编译小程序

```bash
cd miniprogram
npm install
npm run build:mp-weixin
```

微信开发者工具 → 导入项目 → 选择 `miniprogram/dist/build/mp-weixin`，AppID 填自己的或选「测试号」。

## 三、后端地址

`miniprogram/src/utils/api.js` 第一行：

```js
export const BASE_URL = "http://127.0.0.1:9200"; // 真机预览改成电脑局域网 IP
```

- 开发者工具模拟器：保持 `http://127.0.0.1:9200`
- 真机预览：手机与电脑同一 WiFi，填电脑局域网 IP（`ipconfig` 查看）
- 调试时务必勾选开发者工具「不校验合法域名」（本地 HTTP 无证书）

## 四、H5 快速预览（可选）

```bash
cd miniprogram && npx uni --host 127.0.0.1   # 默认 5173，被占自动换 5174
```

浏览器打开即可看全部页面（tabBar 页在底部切换）。H5 端 API 地址自动跟随访问主机，手机扫码访问 `http://<电脑IP>:5174/` 即可联调体验。

## 五、演示数据与体验路径

- 登录：游客模式自动发 token（config.json 的 appid/secret 留空即可；填入真实凭据后走 `jscode2session`）
- 种子账号「茶客小满」自带 收藏×2、茶篮×2、默认地址、优惠券，首开即有内容
- 下单体验：商品页「立即奉茶」→ 结算 → 支付；或茶篮勾选 → 结算
- 物流：`POST /api/orders/{id}/ship` 后自动生成顺丰模拟轨迹，**每分钟推进一站**（已揽收→运输中→分拨→到达→派送→签收），页面 15 秒轮询
- 满 99 元包邮，否则运费 12 元

## 六、已知坑（Windows / 本项目）

1. **Git Bash 里 curl 传中文参数会被转码损坏**——接口测试 remark 用 ASCII；前端走 JSON 无影响
2. **uni-h5 是 hash 路由**——直达子页面要 `/#/pages/xxx/xxx`，shot.html 已处理
3. **mp-weixin 模板限制**——属性表达式里不能有裸 `<`（用 computed/方法），`:class` 对象里带连字符的键必须加引号
4. **微信模拟器不校验域名开关**没开会 request:fail
5. **包体积**：插画已压到 414KB，重新生成图后记得跑 `tools/compress_images.py`
6. 后端改动不会热重载（uvicorn 未加 --reload），改代码后重启进程

## 七、接口回归

```bash
bash tools/api_test.sh    # 需后端已启动；末行输出 ALL_PASS 即 15 步全过
```
