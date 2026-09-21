<template>
  <view class="paper-texture orders">
    <view class="tab-bar row">
      <text v-for="t in tabs" :key="t.v" :class="['tb', status === t.v ? 'tb-on' : '']" @click="setTab(t.v)">{{ t.t }}</text>
    </view>
    <view class="page-pad" style="padding-top:20rpx">
      <view class="tea-card ord" v-for="o in orders" :key="o.id" @click="toDetail(o.id)">
        <view class="row-between ord-head">
          <text class="ord-no">单号 {{ o.order_no }}</text>
          <text :class="['ord-st', 'st-' + o.status]">{{ o.status_text }}</text>
        </view>
        <view class="ord-items" v-for="(it, i) in o.items" :key="i">
          <image class="oi-img" :src="it.image" mode="aspectFill" />
          <view class="grow">
            <view class="ellipsis" style="font-weight:700">{{ it.name }}</view>
            <text class="muted">{{ it.spec_name }} × {{ it.qty }}</text>
          </view>
          <text class="price" style="font-size:26rpx">¥{{ fmt(it.price * it.qty) }}</text>
        </view>
        <view class="row-between ord-foot">
          <text class="muted">{{ (o.created_at || '').slice(0, 16) }}</text>
          <view class="row">
            <text class="ord-btn" v-if="o.status === 'pending'" @click.stop="cancel(o)">取消</text>
            <text class="ord-btn ord-btn-main" v-if="o.status === 'pending'" @click.stop="pay(o)">去支付</text>
            <text class="ord-btn" v-if="o.status === 'paid'" @click.stop="ship(o)">模拟发货</text>
            <text class="ord-btn" v-if="o.status === 'shipped'" @click.stop="toLogistics(o)">查物流</text>
            <text class="ord-btn ord-btn-main" v-if="o.status === 'shipped'" @click.stop="receive(o)">确认收货</text>
            <text class="ord-btn" v-if="o.status === 'completed'" @click.stop="toReview(o)">评鉴</text>
          </view>
        </view>
      </view>
      <view v-if="!orders.length" class="empty"><text class="e-mark">◌</text><text class="e-text">此处尚无茶单</text></view>
    </view>
  </view>
</template>

<script>
import { api, fmtPrice } from "../../utils/api.js";

export default {
  data() {
    return {
      status: "", orders: [],
      tabs: [
        { v: "", t: "全部" }, { v: "pending", t: "待付" }, { v: "paid", t: "待发" },
        { v: "shipped", t: "在途" }, { v: "completed", t: "已毕" },
      ],
    };
  },
  onLoad(q) { this.status = q.status || ""; },
  onShow() { this.load(); },
  methods: {
    fmt: fmtPrice,
    async load() {
      try { this.orders = (await api.orders(this.status)).orders; }
      catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    setTab(v) { this.status = v; this.load(); },
    toDetail(id) { uni.navigateTo({ url: `/pages/order/order?id=${id}` }); },
    toLogistics(o) { uni.navigateTo({ url: `/pages/logistics/logistics?id=${o.id}` }); },
    toReview(o) { uni.navigateTo({ url: `/pages/review/review?oid=${o.id}` }); },
    async pay(o) {
      try {
        await api.orderPay(o.id);
        uni.showToast({ title: "掌柜已收银", icon: "none" });
        this.load();
      } catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    async ship(o) {
      try {
        const j = await api.orderShip(o.id);
        uni.showToast({ title: "已发货 " + j.tracking_no, icon: "none" });
        this.load();
      } catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    async receive(o) {
      await api.orderReceive(o.id);
      this.load();
    },
    async cancel(o) {
      await api.orderCancel(o.id);
      this.load();
    },
  },
};
</script>

<style scoped>
.orders { min-height: 100vh; }
.tab-bar { background: var(--paper-card); border-bottom: 1rpx solid var(--gold-line); padding: 0 10rpx; }
.tb { flex: 1; text-align: center; padding: 24rpx 0; font-size: 26rpx; color: var(--ink-soft); }
.tb-on { color: var(--tea-deep); font-weight: 700; border-bottom: 4rpx solid var(--gold); }
.ord { margin-bottom: 20rpx; padding: 20rpx 22rpx; }
.ord-head { padding-bottom: 14rpx; border-bottom: 1rpx dashed var(--gold-line); }
.ord-no { font-size: 22rpx; color: var(--ink-soft); letter-spacing: 1rpx; }
.ord-st { font-size: 25rpx; font-weight: 700; }
.st-pending { color: var(--cinnabar); }
.st-paid { color: var(--gold); }
.st-shipped { color: var(--tea); }
.st-completed, .st-cancelled { color: var(--ink-soft); }
.ord-items { display: flex; align-items: center; padding: 16rpx 0; }
.oi-img { width: 90rpx; height: 90rpx; border-radius: 10rpx; margin-right: 16rpx; background: var(--tea-light); }
.ord-foot { padding-top: 14rpx; border-top: 1rpx dashed var(--gold-line); }
.ord-btn {
  font-size: 24rpx; color: var(--tea-deep); border: 1rpx solid var(--tea);
  border-radius: 24rpx; padding: 8rpx 24rpx; margin-left: 14rpx;
}
.ord-btn-main { background: var(--tea); color: #fffdf6; }
</style>
