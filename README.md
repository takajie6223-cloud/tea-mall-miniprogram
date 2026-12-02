# 🍵 一叶春秋 · 国风茶叶商城小程序

> **EN:** "One Leaf, All Seasons" is a self-hosted, Chinese-style tea e-commerce WeChat mini-program that runs entirely on your LAN — no public server required. A uni-app (Vue 3) frontend with a guofeng design system (rice-paper texture, tea-green / cinnabar / gilt palette, vertical titles, seal-style buttons) covers 18 pages from browsing and search to cart, coupons, checkout, orders and simulated SF-style logistics, backed by a FastAPI + SQLite (WAL) service with ready-to-run demo seed data. Guest-mode login works out of the box; add real WeChat credentials to switch to `jscode2session` login.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-FastAPI-009688.svg)](https://fastapi.tiangolo.com/)
[![Vue 3](https://img.shields.io/badge/Vue%203-uni--app-42b883.svg)](https://uniapp.dcloud.net.cn/)
[![SQLite](https://img.shields.io/badge/SQLite-WAL-003b57.svg)](https://www.sqlite.org/wal.html)
[![GitHub stars](https://img.shields.io/github/stars/takajie6223-cloud/tea-mall-miniprogram?style=social)](https://github.com/takajie6223-cloud/tea-mall-miniprogram)

**一间开在自家局域网里的国风茶铺：宣纸底纹、竖排雅题、朱砂印章，浏览、寻茶、藏茶、下单、看物流轨迹——18 个页面全部本地跑通，无需公网服务器，开箱即有演示数据可逛。**

---

## 📖 目录

- [一分钟了解](#-一分钟了解)
- [它能做什么](#-它能做什么)
- [部署安装](#-部署安装)
- [技术栈与架构](#-技术栈与架构)
- [目录结构](#-目录结构)
- [隐私与数据](#-隐私与数据)
- [已知坑与开发者说明](#-已知坑与开发者说明)
- [许可证](#-许可证)
- [支持与 Star](#-支持与-star)

---

## 🚀 一分钟了解

| | |
|---|---|
| **是什么** | 一体化自托管国风茶叶商城：uni-app（Vue 3）小程序前端 + FastAPI 后端 + SQLite，局域网内完整运行 |
| **跑在哪** | 你自己的电脑。后端 `:9200`，手机与电脑同一 Wi-Fi 即可真机预览；也可一键起 H5 在浏览器里逛 |
| **页面规模** | **18 个页面**：茶铺 / 茶市 / 寻茶 / 茶品详情 / 茶篮 / 藏茶阁 / 我的 / 结算 / 订单 / 物流 / 地址 / 优惠券 / 茶文资讯 / 评价 / 关于等 |
| **开箱数据** | 种子脚本一次灌入 **6 大茶类、12 款茶品、3 张优惠券、5 篇茶文、9 条评价**，演示账号「茶客小满」自带收藏、茶篮、默认地址与优惠券，首开即有内容 |
| **国风视觉** | 纯插画国风设计系统：宣纸噪点底纹、茶青 / 朱砂 / 缃金配色、宋体、竖排标题、印章式按钮，全站 CSS 变量统一驱动 |
| **完整闭环** | 浏览 → 收藏 → 茶篮 → 用券结算 → 支付 → 模拟发货 → 物流轨迹逐站推进 → 收货评价，15 步接口回归一键验证 |

**适合谁：** 想在自家局域网跑一个完整电商小程序练手全栈联调的开发者；喜欢国风视觉、想参考 uni-app 设计系统落地的同学；以及需要一个可二次开发的茶饮/文创类商城脚手架的人。

---

## ✨ 它能做什么

### 🏮 国风茶铺，首开即逛

首页聚合横幅、六大茶类入口、热门茶品与时令推荐；「茶市」按分类浏览并可按价格等排序；「寻茶」支持关键词搜索。每款茶都有产地、季节、发酵度、标签、茶人故事与冲泡指南（水温 / 茶具 / 手法 / 出汤时间），规格可选（罐装、礼盒、泡袋等，含加价与独立库存）。

| 茶铺首页 | 茶市 | 茶品详情 |
|:---:|:---:|:---:|
| <img src="docs/screenshots/01-home.png" width="260" alt="茶铺首页"> | <img src="docs/screenshots/03-market.png" width="260" alt="茶市"> | <img src="docs/screenshots/02-goods.png" width="260" alt="茶品详情"> |

### 🧺 茶篮、藏茶与优惠券

茶品可加入「茶篮」（购物车，支持改量与勾选结算）或收进「藏茶阁」（收藏）。结算时可选用优惠券（满额立减），订单预览实时算清商品金额、优惠、运费与应付：**商品金额满 ¥99 包邮，否则运费 ¥12**。也支持商品页「立即奉茶」直购结算。

| 茶篮 | 藏茶阁（收藏） |
|:---:|:---:|
| <img src="docs/screenshots/04-cart.png" width="300" alt="茶篮"> | <img src="docs/screenshots/05-fav.png" width="300" alt="藏茶阁"> |

### 📦 订单与会「走」的物流轨迹

下单后订单按「待付款 → 待发货 → 待收货 → 已完成」流转。支付后调用发货接口即生成顺丰风格的模拟运单（`SF` + 12 位数字），轨迹共 6 站（已揽收 → 运输中 → 到达分拨中心 → 到达目的地城市 → 派送中 → 已签收），**每分钟推进一站**，约 6 分钟走完全程；物流页 15 秒轮询刷新，派送节点带虚构快递员姓名与脱敏电话。收货后可提交星级评价。真实快递接口需要企业资质与授权 key，本地体验版刻意不发任何外网请求，轨迹由后端按发货时刻纯本地推算。

| 我的订单 | 物流轨迹 |
|:---:|:---:|
| <img src="docs/screenshots/06-order.png" width="300" alt="我的订单"> | <img src="docs/screenshots/07-logistics.png" width="300" alt="物流轨迹"> |

### 🍃 茶事知微：茶文与评价

「茶事知微」收录茶文化文章（列表 + 详情长文），商品页聚合茶友评鉴（星级与文字评价），逛茶之余也能读茶。演示数据含 5 篇茶文与 9 条示例评价。

| 茶文资讯 |
|:---:|
| <img src="docs/screenshots/08-articles.png" width="300" alt="茶文资讯"> |

### 👤 游客模式开箱即用

默认游客模式：`config.json` 中微信 `appid/secret` 留空时，后端自动发放游客 token，种子账号「茶客小满」自带收藏 ×2、茶篮 ×2、默认地址与优惠券，打开就有内容可逛。填入真实微信凭据后自动切换为 `jscode2session` 真实登录。前端对 401 做了静默自愈：旧 token 失效时自动重登一次并重放请求（并发合并、不递归）。

> 上述截图为 H5 实机截图，画面数据来自演示种子数据（茶客小满等均为虚构示例账号）。

### 📄 18 个页面一览

| Tab | 页面 | 说明 |
|---|---|---|
| 茶铺 | `pages/index` | 首页聚合：横幅、分类、热门、时令 |
| 茶市 | `pages/market` | 分类浏览与排序 |
| 茶篮 | `pages/cart` | 购物车：改量、勾选、去结算 |
| 藏茶 | `pages/fav` | 收藏列表（藏茶阁） |
| 我的 | `pages/mine` | 个人中心：订单/收藏等计数入口 |
| — | `pages/goods` | 茶品详情：规格、故事、冲泡、评价 |
| — | `pages/search` | 寻茶：关键词搜索 |
| — | `pages/checkout` | 确认订单：地址、优惠券、金额预览 |
| — | `pages/orders` / `pages/order` | 订单列表 / 订单详情 |
| — | `pages/logistics` | 物流轨迹（15 秒轮询） |
| — | `pages/address` / `pages/addressedit` | 收货地址列表 / 编辑 |
| — | `pages/coupons` | 我的优惠券 |
| — | `pages/articles` / `pages/article` | 茶文列表 / 茶文详情 |
| — | `pages/review` | 茶友评鉴：提交评价 |
| — | `pages/about` | 关于茶铺 |

---

## 🛠️ 部署安装

### 前置条件

- **Python 3** 与 pip（后端）、**Node.js** 与 npm（前端构建）
- **微信开发者工具**（导入与预览小程序）；只看 H5 可跳过
- 真机预览：手机与电脑同一 Wi-Fi；AppID 可填自己的，也可先用开发者工具的「测试号」跑模拟器

### 第 1 步：克隆仓库

```bash
git clone https://github.com/takajie6223-cloud/tea-mall-miniprogram.git
cd tea-mall-miniprogram
```

### 第 2 步：后端环境与配置

```bash
cd backend
python -m venv .venv

# Windows
.venv\Scripts\pip install -r requirements.txt
# macOS / Linux
.venv/bin/pip install -r requirements.txt

cp config.example.json config.json
```

编辑 `backend/config.json`：把 `jwtSecret` 换成你自己的随机串（可用 `python -c "import secrets; print(secrets.token_urlsafe(32))"` 生成）；`wechat.appid/secret` 留空即游客模式，填入真实凭据则走 `jscode2session` 登录。`config.json` 与 `backend/data/` 均已在 `.gitignore` 中，不会被提交。

后端依赖（`backend/requirements.txt`）：`fastapi`、`uvicorn[standard]`、`httpx`、`PyJWT`。

### 第 3 步：灌入演示数据并启动后端

```bash
cd backend
PY=.venv/Scripts/python        # Windows；macOS/Linux 用 .venv/bin/python

# 灌演示数据（可重复执行，会清空重建演示库）
"$PY" ../tools/seed.py

# 启动服务（监听 0.0.0.0:9200）
"$PY" -m uvicorn app.main:app --host 0.0.0.0 --port 9200

# 冒烟检查：应返回 {"ok":true}
curl http://127.0.0.1:9200/api/health
```

种子数据内容：6 大茶类（绿茶 / 红茶 / 乌龙 / 普洱 / 白茶 / 花茶）、12 款茶品（含规格、故事与冲泡指南）、3 张优惠券、5 篇茶文、9 条评价，以及演示账号「茶客小满」的收藏、茶篮、默认地址与优惠券。

> ⚠️ `seed.py` 会**清空重建**演示数据。已在库里放了自己的数据时，重跑前请先备份 `backend/data/tea.db`。

首次上真机需放行防火墙端口（Windows 管理员终端）：

```bat
netsh advfirewall firewall add rule name="tea-mp-backend-9200" dir=in action=allow protocol=TCP localport=9200
```

### 第 4 步：编译并导入小程序

```bash
cd miniprogram
npm install
npm run build:mp-weixin
```

微信开发者工具 → 导入项目 → 选择 `miniprogram/dist/build/mp-weixin`，AppID 填自己的或选「测试号」。

前端技术栈（`miniprogram/package.json`）：uni-app `3.0.0-5020620260917001`（Vue 3.4 + Vite 5.2），脚本 `build:mp-weixin` 即 `uni build -p mp-weixin`。

### 第 5 步：配置后端地址

`miniprogram/src/utils/api.js` 开头即后端地址：

```js
let base = "http://127.0.0.1:9200"; // 微信模拟器直连；真机小程序改成电脑局域网 IP
```

- **开发者工具模拟器**：保持 `http://127.0.0.1:9200`。
- **真机预览**：手机与电脑同一 WiFi，改成电脑的局域网 IP（`ipconfig` 查看）。
- 调试时务必勾选开发者工具「**不校验合法域名**」（本地 HTTP 无证书，没开会 `request:fail`）。

### 第 6 步（可选）：H5 快速预览

不想开开发者工具时，可直接起 H5 在浏览器里逛全部页面：

```bash
cd miniprogram && npx uni --host 127.0.0.1   # 默认 5173，被占自动换 5174
```

H5 端 API 地址自动跟随访问主机（`http://<访问主机>:9200`），手机浏览器打开 `http://<电脑IP>:5174/` 即可联调体验（tabBar 页在底部切换）。

### 部署验证清单

- [ ] `curl http://127.0.0.1:9200/api/health` 返回 `{"ok":true}`
- [ ] `seed.py` 输出 6 分类 / 12 茶品 / 5 文章 / 9 评价
- [ ] 开发者工具导入 `dist/build/mp-weixin` 且已勾「不校验合法域名」
- [ ] 首页能看到分类与热门茶品，茶篮里已有演示商品
- [ ] 走通一次下单 → 支付 → 发货，物流页能看到逐站推进的轨迹

### 体验路径速览

1. 首页点一款茶 → 详情页选规格 →「加入茶篮」或「立即奉茶」；
2. 茶篮勾选商品 → 结算 → 选优惠券 → 确认金额（满 ¥99 包邮）→ 支付；
3. 订单页对已支付订单发货 → 打开物流轨迹，看它每分钟推进一站；
4. 签收后到订单里提交评价，再去茶文页读一篇茶事。

---

## 🏗️ 技术栈与架构

### 技术栈

| 层 | 技术 | 说明 |
|---|---|---|
| 小程序前端 | uni-app（Vue 3.4）+ Vite 5.2 | 编译为微信小程序，同时可跑 H5 预览 |
| 设计系统 | CSS 变量 + 通用类（`src/styles/vars.css`） | 宣纸底纹、茶青/朱砂/缃金色板、竖排标题、印章按钮，全站统一 |
| 后端服务 | Python + FastAPI + Uvicorn | 8 组路由：auth / goods / fav / cart / address / coupon / order / content |
| 数据存储 | SQLite（WAL 模式，自动建表） | `backend/data/tea.db`，商品/规格/订单/评价/文章等 13 张表 |
| 鉴权 | JWT（PyJWT） | 游客 token 开箱即用；填微信凭据后走 `jscode2session` |
| 物流 | 本地模拟引擎（`services/logistics.py`） | 顺丰风格轨迹，1 分钟推进一站，零外网请求 |

### 请求与数据流

```
小程序 / H5 (uni-app Vue3)
   │  http://本机IP:9200   （Authorization: Bearer <token>）
   ▼
backend/  FastAPI（:9200）
   ├─ auth     游客登录 / 微信 jscode2session → JWT
   ├─ goods    首页聚合 / 分类列表 / 搜索 / 茶品详情（含规格与评价）
   ├─ fav/cart 收藏（藏茶）/ 茶篮增删改查
   ├─ coupon   优惠券领取与核销
   ├─ address  收货地址 CRUD 与默认地址
   ├─ order    订单预览（运费/优惠/应付）→ 下单 → 支付 → 发货 → 物流 → 收货
   └─ content  茶文列表与详情
   ▼
SQLite tea.db（WAL）：users / categories / goods / goods_specs / favorites / cart_items
                      addresses / coupons / user_coupons / orders / order_items / reviews / articles
```

### 关键业务规则

- **运费**：商品金额满 ¥99 包邮，否则运费 ¥12（`FREE_FREIGHT = 99.0` / `FREIGHT = 12.0`，订单预览与下单共用同一套金额计算，应付最低 0.01 元）。
- **订单状态机**：`pending`（待付款）→ `paid`（待发货）→ `shipped`（待收货）→ `completed`（已完成）；下单时写入地址快照，后续改地址不影响历史订单。
- **物流模拟**：发货生成 `SF` + 12 位运单号；轨迹按发货时刻推算当前站点（每 60 秒一站，共 6 站，约 6 分钟到签收），派送节点含虚构快递员与脱敏电话（`138****xxxx` 形式）。
- **优惠券**：按门槛（threshold）立减（discount），用户券有未使用/已使用状态，下单时核销。
- **401 自愈**：前端请求遇 401 时静默重登一次并重放原请求，并发请求合并为一次重登。

### 国风设计系统（`miniprogram/src/styles/vars.css`）

- **色板**：茶青 `--tea: #3a5f46`、深茶青 `#2c4a36`、米宣 `--paper: #f7f3e9`、宣纸白 `#fffdf6`、墨色 `#2b2b2b`、朱砂 `--cinnabar: #b03a2e`、缃金 `--gold: #c8a165`。
- **字体**：宋体系（`"Songti SC", "STSong", "SimSun", serif`），正文 28rpx / 行高 1.6。
- **质感**：双层径向渐变噪点模拟宣纸底纹；卡片为宣纸白 + 细金边 + 柔和投影。
- **标志元素**：竖排雅题（`writing-mode: vertical-lr` + 大字距）配英文小字、朱砂印章式按钮、纯插画茶品图（已压缩至约 414 KB，保小程序包 < 2 MB）。

---

## 📁 目录结构

```
tea-mall-miniprogram/
├── backend/                 FastAPI 后端
│   ├── app/
│   │   ├── routers/         auth / goods / fav / cart / address / coupon / order / content
│   │   ├── services/        logistics.py（物流轨迹模拟：1 分钟推进一站）
│   │   ├── db.py            SQLite 建表（WAL 模式）与连接管理
│   │   └── security.py      JWT 鉴权
│   ├── data/tea.db          SQLite 数据库（自动建表，不入库）
│   ├── config.example.json  配置模板（复制为 config.json 后填写，config.json 不入库）
│   └── requirements.txt     后端依赖
├── miniprogram/             uni-app Vue3 前端
│   ├── src/pages/           18 个页面（茶铺/茶市/寻茶/茶品/茶篮/藏茶/我的/结算/订单/物流/地址/券/茶文/评价/关于）
│   ├── src/styles/vars.css  国风设计系统（CSS 变量 + 通用类）
│   ├── src/utils/api.js     API 封装（BASE_URL、token、401 自愈）
│   └── dist/build/mp-weixin 微信开发者工具导入这个目录
├── tools/
│   ├── seed.py              演示数据（6 分类 12 茶品 3 券 5 文章 9 评价，可重复执行）
│   ├── api_test.sh          15 步接口回归（全过打印 ALL_PASS）
│   └── compress_images.py   插画压缩（约 414 KB，保小程序包 < 2 MB）
└── docs/screenshots/        H5 实机截图
```

---

## 🔐 隐私与数据

- **全部数据留在本机**：商品、订单、地址、评价等均写入本地 `backend/data/tea.db`（SQLite WAL），后端不向任何外部服务发送请求——物流轨迹亦为本地按时间推算的模拟数据，运单号、快递员姓名与脱敏电话均为虚构生成。
- **密钥不入库**：`backend/config.json`（含 `jwtSecret` 与可选微信凭据）与 `backend/data/` 均已在 `.gitignore` 中；请把 `jwtSecret` 换成随机值后再使用。
- **演示数据为虚构示例**：种子账号「茶客小满」、示例地址、茶文与评价均为虚构内容，截图亦基于演示数据；接入真实经营前请替换为你自己的商品与文案，并自行完成支付、物流等真实服务的资质与对接（本项目支付为状态流转演示，未对接真实支付渠道）。
- **游客模式说明**：`appid/secret` 留空时后端发放游客 token，仅适合本机体验；对外使用请填入真实微信凭据并按微信平台规则完成小程序备案与类目审核。

---

## 🧪 已知坑与开发者说明

1. **Git Bash 里 curl 传中文参数会被转码损坏**——接口测试的 `remark` 用 ASCII；前端走 JSON 无影响。
2. **uni-h5 是 hash 路由**——直达子页面要 `/#/pages/xxx/xxx`，截图页 `shot.html` 已处理。
3. **mp-weixin 模板限制**——属性表达式里不能有裸 `<`（改用 computed/方法），`:class` 对象里带连字符的键必须加引号。
4. **微信模拟器「不校验合法域名」开关没开会 `request:fail`**——本地 HTTP 调试必开（见部署第 5 步）。
5. **包体积**：插画已压到约 414 KB；重新生成图片后记得跑 `tools/compress_images.py`，保小程序包 < 2 MB。
6. **后端改动不会热重载**（uvicorn 未加 `--reload`），改代码后重启进程。
7. **真机连不上后端时先查三件事**：`BASE_URL` 是否已改成电脑局域网 IP、手机与电脑是否同一 WiFi、防火墙是否放行 9200。
8. **`seed.py` 会清空重建演示库**——库中有自有数据时重跑前先备份 `backend/data/tea.db`。

### 接口回归（15 步）

```bash
bash tools/api_test.sh    # 需后端已启动（:9200）；末行输出 ALL_PASS 即 15 步全过
```

回归覆盖：游客登录 → 首页聚合 → 商品列表/详情 → 收藏增查 → 加入茶篮 → 优惠券与地址 → 订单预览 → 下单与支付 → 模拟发货 → 物流轨迹 → 收货 → 提交评价 → 茶文详情 → 订单列表与个人中心计数 → 直购预览。

---

## 📄 许可证

代码以 **MIT** 许可发布，见 [LICENSE](LICENSE)。演示茶品文案、茶文与插画为示例内容，商用前请替换为你自有或已获授权的素材。

---

## ⭐ 支持与 Star

如果这间小茶铺对你有帮助，欢迎点个 **Star** ⭐，让更多喜欢国风小程序的人看到它。

- 遇到部署问题、发现页面或接口 bug、或有功能与设计建议，请通过 **GitHub Issues** 反馈（这是本项目唯一的联系渠道）。
- 提 Issue 时建议附上：运行环境（模拟器 / 真机 / H5）、后端日志片段、复现步骤与期望结果；界面问题附截图更佳。
- 请勿在 Issue 中粘贴真实收货地址、电话或任何密钥。

---

<sub>一叶春秋 · 国风茶叶商城小程序 · 自托管体验版 · by takajie6223-cloud (Jason)</sub>
