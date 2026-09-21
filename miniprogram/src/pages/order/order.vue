<template>
  <view class="paper-texture odt" v-if="o">
    <view :class="['odt-hero', 'hero-' + o.status]">
      <view class="v-title">
        <text class="vt-cn">{{ o.status_text }}</text>
        <text class="vt-en">{{ o.order_no }}</text>
      </view>
      <text class="seal odt-seal">印</text>
    </view>
    <view class="page-pad" style="padding-top:0">
      <view class="tea-card addr">
        <view class="row"><text class="ad-name">{{ o.address.name }}</text><text class="ad-phone">{{ o.address.phone }}</text></view>
        <view class="ad-detail">{{ o.address.province }}{{ o.address.city }}{{ o.address.district }} {{ o.address.detail }}</view>
      </view>

      <view v-if="o.tracking_no" class="tea-card logi-row" @click="toLogistics">
        <text class="lr-ic">驿</text>
        <view class="grow">
          <view style="font-size:26rpx;font-weight:700">运单 {{ o.tracking_no }}</view>
          <text class="muted">{{ o.logistics_signed ? '已签收 · 点看全程' : '在途奔忙 · 点看轨迹' }}</text>
        </view>
        <text class="mn-ar">›</text>
      </view>

      <view class="tea-card" style="margin-top:20rpx;padding:8rpx 22rpx">
        <view class="ck-item" v-for="it in o.items" :key="it.id">
          <image class="cki-img" :src="it.image" mode="aspectFill" @click="toGoods(it.goods_id)" />
          <view class="grow">
            <view class="ellipsis" style="font-weight:700">{{ it.name }}</view>
            <text class="tag">{{ it.spec_name }}</text>
          </view>
          <view class="col" style="align-items:flex-end">
            <text class="price" style="font-size:26rpx">¥{{ fmt(it.price) }}</text>
            <text class="muted">×{{ it.qty }}</text>
          </view>
        </view>
      </view>

      <view class="tea-card sums">
        <view class="row-between sm-row"><text>茶银</text><text>¥{{ fmt(o.goods_amount) }}</text></view>
        <view class="row-between sm-row"><text>运费</text><text>{{ o.freight > 0 ? '¥' + fmt(o.freight) : '免运费' }}</text></view>
        <view class="row-between sm-row" v-if="o.discount > 0"><text>券惠</text><text style="color:var(--cinnabar)">-¥{{ fmt(o.discount) }}</text></view>
        <view class="row-between sm-row" v-if="o.remark"><text>留言</text><text class="ellipsis" style="max-width:420rpx">{{ o.remark }}</text></view>
        <view class="row-between sm-row"><text>下单</text><text>{{ (o.created_at || '').slice(0, 16) }}</text></view>
        <view class="row-between sm-row total"><text>实付</text><text class="price" style="font-size:36rpx">¥{{ fmt(o.pay_amount) }}</text></view>
      </view>
    </view>

    <view class="act-bar">
      <block v-if="o.status === 'pending'">
        <view class="btn-ghost ab-btn" @click="cancel">取消订单</view>
        <view class="btn-seal ab-btn ab-main" @click="pay">奉银支付</view>
      </block>
      <block v-else-if="o.status === 'paid'">
        <view class="btn-seal ab-btn ab-main" @click="ship">模拟发货（演示）</view>
      </block>
      <block v-else-if="o.status === 'shipped'">
        <view class="btn-ghost ab-btn" @click="toLogistics">物流轨迹</view>
        <view class="btn-seal ab-btn ab-main" @click="receive">确认收货</view>
      </block>
      <block v-else-if="o.status === 'completed'">
        <view class="btn-ghost ab-btn" @click="toLogistics">再看物流</view>
        <view class="btn-seal ab-btn ab-main" @click="toReview">写下评鉴</view>
      </block>
      <block v-else>
        <view class="btn-ghost ab-btn" @click="back">返回</view>
      </block>
    </view>
    <view style="height:150rpx"></view>
  </view>
</template>

<script>
import { api, fmtPrice } from "../../utils/api.js";

export default {
  data() { return { o: null, id: "" }; },
  onLoad(q) {
    this.id = q.id;
    this.load();
  },
  onShow() { if (this.o) this.load(); },
  methods: {
    fmt: fmtPrice,
    async load() {
      try { this.o = await api.orderDetail(this.id); }
      catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    async pay() {
      await api.orderPay(this.id);
      uni.showToast({ title: "掌柜已收银", icon: "none" });
      this.load();
    },
    async ship() {
      const j = await api.orderShip(this.id);
      uni.showToast({ title: "已发货 " + j.tracking_no, icon: "none" });
      this.load();
    },
    async receive() { await api.orderReceive(this.id); this.load(); },
    async cancel() { await api.orderCancel(this.id); this.load(); },
    toLogistics() { uni.navigateTo({ url: `/pages/logistics/logistics?id=${this.id}` }); },
    toReview() { uni.navigateTo({ url: `/pages/review/review?oid=${this.id}` }); },
    toGoods(id) { uni.navigateTo({ url: `/pages/goods/goods?id=${id}` }); },
    back() { uni.navigateBack(); },
  },
};
</script>

<style scoped>
.odt { min-height: 100vh; }
.odt-hero {
  padding: 44rpx 34rpx 70rpx; display: flex; align-items: center; position: relative;
  background: linear-gradient(135deg, var(--tea) 0%, var(--tea-deep) 100%);
}
.hero-pending { background: linear-gradient(135deg, #8c2b21, var(--cinnabar)); }
.hero-paid { background: linear-gradient(135deg, #8a6a2f, var(--gold)); }
.hero-completed, .hero-cancelled { background: linear-gradient(135deg, #55524a, #7a766a); }
.odt-hero .vt-cn { color: #fffdf6; font-size: 40rpx; }
.odt-hero .vt-en { color: rgba(255, 253, 246, 0.75); }
.odt-seal { position: absolute; right: 34rpx; top: 40rpx; background: rgba(255, 253, 246, 0.9); color: var(--cinnabar); }
.addr { padding: 24rpx 26rpx; margin-top: -40rpx; position: relative; }
.ad-name { font-size: 30rpx; font-weight: 700; margin-right: 16rpx; }
.ad-phone { color: var(--ink-soft); font-size: 25rpx; }
.ad-detail { font-size: 25rpx; color: var(--ink-soft); margin-top: 8rpx; }
.logi-row { margin-top: 20rpx; padding: 22rpx 26rpx; display: flex; align-items: center; }
.lr-ic {
  width: 56rpx; height: 56rpx; border-radius: 10rpx; background: var(--tea-light); color: var(--tea-deep);
  display: flex; align-items: center; justify-content: center; font-weight: 700; margin-right: 18rpx; font-size: 28rpx;
}
.ck-item { display: flex; align-items: center; padding: 18rpx 0; border-bottom: 1rpx dashed var(--gold-line); }
.ck-item:last-child { border-bottom: none; }
.cki-img { width: 100rpx; height: 100rpx; border-radius: 10rpx; margin-right: 16rpx; background: var(--tea-light); }
.sums { margin-top: 20rpx; padding: 10rpx 26rpx; }
.sm-row { padding: 18rpx 0; border-bottom: 1rpx dashed var(--gold-line); font-size: 26rpx; }
.sm-row:last-child { border-bottom: none; }
.total { font-weight: 700; }
.act-bar {
  position: fixed; left: 0; right: 0; bottom: 0; display: flex; gap: 18rpx;
  background: var(--paper-card); border-top: 1rpx solid var(--gold-line);
  padding: 16rpx 24rpx calc(env(safe-area-inset-bottom) + 16rpx);
}
.ab-btn { flex: 1; }
.ab-main { letter-spacing: 6rpx; }
</style>
