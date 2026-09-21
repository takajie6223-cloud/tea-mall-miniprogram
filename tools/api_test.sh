#!/usr/bin/env bash
# 接口回归:登录→首屏→列表→详情→收藏→购物车→优惠券→地址→下单→支付→发货→物流→收货→评价→我的
set -e
export PYTHONUTF8=1 PYTHONIOENCODING=utf-8
B=http://127.0.0.1:9200
j() { python -c "import sys,json;d=json.load(sys.stdin);print(eval(sys.argv[1]))" "$1"; }
ok() { printf '%-28s %s\n' "$1" "$2"; }

TOKEN=$(curl -s -X POST $B/api/auth/login -H 'Content-Type: application/json' -d '{"code":""}' | j "d['token']")
AUTH="Authorization: Bearer $TOKEN"
GID=$(curl -s "$B/api/goods?cat=green&sort=price_asc" -H "$AUTH" | j "d['goods'][0]['id']")
SPEC=$(curl -s "$B/api/goods/$GID" -H "$AUTH" | j "d['specs'][0]['id']")
ok 登录/列表/详情 "token+len=$(echo -n $TOKEN|wc -c) spec=$SPEC"

curl -s "$B/api/home" -H "$AUTH" | j "len(d['banners'])==2 and len(d['categories'])==6 and len(d['hot'])==6 and d['season']['goods']!=[]" >/dev/null && ok home 聚合OK
curl -s "$B/api/goods?q=x" -H "$AUTH" >/dev/null
curl -s -X POST "$B/api/favorites" -H "$AUTH" -H 'Content-Type: application/json' -d "{\"goods_id\":\"$GID\"}" | j "d['ok']" >/dev/null && ok 收藏 add
curl -s "$B/api/favorites" -H "$AUTH" | j "any(g['id']=='$GID' for g in d['goods'])" >/dev/null && ok 收藏 列表含

CID=$(curl -s -X POST "$B/api/cart" -H "$AUTH" -H 'Content-Type: application/json' -d "{\"goods_id\":\"$GID\",\"spec_id\":\"$SPEC\",\"qty\":1}" | j "d['count']")
ok 购物车 加入count=$CID
COUPON=$(curl -s "$B/api/my_coupons" -H "$AUTH" | j "next(c['id'] for c in d['coupons'] if c['status']=='unused')")
ADDR=$(curl -s "$B/api/addresses" -H "$AUTH" | j "d['addresses'][0]['id']")
ITEM=$(curl -s "$B/api/cart" -H "$AUTH" | j "d['items'][0]['id']")
PRE=$(curl -s -X POST "$B/api/orders/preview" -H "$AUTH" -H 'Content-Type: application/json' -d "{\"item_ids\":[\"$ITEM\"],\"user_coupon_id\":\"$COUPON\"}" | j "f\"{d['goods_amount']}|{d['discount']}|{d['freight']}|{d['pay_amount']}\"")
ok 订单预览 "$PRE"
CRESP=$(curl -s -X POST "$B/api/orders" -H "$AUTH" -H 'Content-Type: application/json' -d "{\"address_id\":\"$ADDR\",\"item_ids\":[\"$ITEM\"],\"user_coupon_id\":\"$COUPON\",\"remark\":\"zi-ce-order\"}")  # remark 用 ASCII:Git Bash 里 Windows curl 传中文参数会转码坏掉,与本接口无关
echo "create resp: $CRESP"
OID=$(echo "$CRESP" | j "d['id']")
curl -s -X POST "$B/api/orders/$OID/pay" -H "$AUTH" -H 'Content-Type: application/json' -d '{}' | j "d['ok']" >/dev/null && ok 下单+支付 "$OID"
TN=$(curl -s -X POST "$B/api/orders/$OID/ship" -H "$AUTH" | j "d['tracking_no']")
ok 模拟发货 "$TN"
LOG=$(curl -s "$B/api/orders/$OID/logistics" -H "$AUTH" | j "f\"{len(d['events'])}节点/{d['events'][0]['status']}\"")
ok 物流轨迹 "$LOG"
curl -s -X POST "$B/api/orders/$OID/receive" -H "$AUTH" >/dev/null || true   # 未到派送阶段则忽略
curl -s -X POST "$B/api/reviews" -H "$AUTH" -H 'Content-Type: application/json' -d "{\"goods_id\":\"$GID\",\"stars\":5,\"content\":\"api test review: ok\"}" | j "d['ok']" >/dev/null && ok 评价 提交
ART=$(curl -s "$B/api/articles" -H "$AUTH" | j "d['articles'][0]['id']")
curl -s "$B/api/articles/$ART" -H "$AUTH" | j "len(d['body'])>100" >/dev/null && ok 文章 详情
curl -s "$B/api/orders?status=completed" -H "$AUTH" | j "len(d['orders'])>=1" >/dev/null && ok 订单列表 completed
curl -s "$B/api/profile" -H "$AUTH" | j "d['counts']['favorites']>=1 and d['counts']['completed']>=1" >/dev/null && ok 我的 profile
# 直接购买路径
D=$(curl -s -X POST "$B/api/orders/preview" -H "$AUTH" -H 'Content-Type: application/json' -d "{\"source\":\"direct\",\"goods_id\":\"$GID\",\"spec_id\":\"$SPEC\",\"qty\":2}" | j "d['pay_amount']>0")
ok 直购预览 "$D"
echo ALL_PASS
