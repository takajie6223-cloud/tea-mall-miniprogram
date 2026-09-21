<template>
  <view class="paper-texture cart">
    <view v-if="!items.length" class="empty" style="padding-top:200rpx">
      <text class="e-mark">◌</text>
      <text class="e-text">茶篮空空 · 去茶市挑几味</text>
      <view class="btn-seal" style="width:300rpx;margin-top:40rpx" @click="goMarket">逛 茶 市</view>
    </view>
    <block v-else>
      <view class="page-pad" style="padding-top:20rpx">
        <view class="c-row tea-card" v-for="it in items" :key="it.id">
          <view :class="['ck', it.checked ? 'ck-on' : '']" @click="toggle(it)">✓</view>
          <image class="c-img" :src="it.image" mode="aspectFill" @click="toGoods(it.goods_id)" />
          <view class="grow">
            <view class="c-name ellipsis">{{ it.name }}</view>
            <text class="tag">{{ it.spec_name }}</text>
            <view class="row-between" style="margin-top:10rpx">
              <text class="price"><text class="p-sym">¥</text><text class="p-num">{{ fmt(it.price) }}</text></text>
              <view class="stepper row">
                <text class="st-btn" @click="setQty(it, it.qty - 1)">－</text>
                <text class="st-num">{{ it.qty }}</text>
                <text class="st-btn" @click="setQty(it, it.qty + 1)">＋</text>
              </view>
            </view>
          </view>
          <text class="c-del" @click="remove(it)">✕</text>
        </view>
      </view>
      <view class="c-bar">
        <view :class="['ck', allChecked ? 'ck-on' : '']" @click="toggleAll">✓</view>
        <text class="muted" style="margin-left:14rpx">全选</text>
        <view class="grow row-between">
          <view class="col" style="align-items:flex-end">
            <view>合计 <text class="price" style="font-size:34rpx">¥{{ fmt(total) }}</text></view>
            <text class="muted">{{ tip }}</text>
          </view>
        </view>
        <view class="btn-seal" style="width:230rpx;margin-left:16rpx" @click="checkout">结算({{ nChecked }})</view>
      </view>
      <view style="height:130rpx"></view>
    </block>
  </view>
</template>

<script>
import { api, fmtPrice } from "../../utils/api.js";

export default {
  data() { return { items: [] }; },
  computed: {
    nChecked() { return this.items.filter((i) => i.checked).length; },
    allChecked() { return this.items.length && this.nChecked === this.items.length; },
    total() { return this.items.filter((i) => i.checked).reduce((s, i) => s + i.price * i.qty, 0); },
    tip() {
      const g = this.total;
      return g >= 99 ? "已满 99，免运费" : `再选 ¥${fmtPrice(99 - g)} 免运费`;
    },
  },
  onShow() { this.load(); },
  methods: {
    fmt: fmtPrice,
    async load() {
      try { this.items = (await api.cart()).items; }
      catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    toggle(it) { it.checked = !it.checked; },
    toggleAll() {
      const v = !this.allChecked;
      this.items.forEach((i) => (i.checked = v));
    },
    async setQty(it, q) {
      if (q < 1) q = 1;
      try { await api.cartQty(it.id, q); it.qty = q; }
      catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    async remove(it) {
      await api.cartDel(it.id);
      this.items = this.items.filter((i) => i.id !== it.id);
    },
    goMarket() { uni.switchTab({ url: "/pages/market/market" }); },
    toGoods(id) { uni.navigateTo({ url: `/pages/goods/goods?id=${id}` }); },
    checkout() {
      if (!this.nChecked) return uni.showToast({ title: "先勾几味茶", icon: "none" });
      const ids = this.items.filter((i) => i.checked).map((i) => i.id);
      uni.navigateTo({ url: `/pages/checkout/checkout?ids=${ids.join(",")}` });
    },
  },
};
</script>

<style scoped>
.cart { min-height: 100vh; padding-top: 10rpx; }
.c-row { display: flex; align-items: center; padding: 22rpx 20rpx; margin-bottom: 18rpx; position: relative; }
.ck {
  width: 40rpx; height: 40rpx; border-radius: 50%; border: 2rpx solid var(--gold);
  color: transparent; font-size: 24rpx; display: flex; align-items: center; justify-content: center;
  flex-shrink: 0; margin-right: 16rpx;
}
.ck-on { background: var(--tea); border-color: var(--tea); color: #fffdf6; }
.c-img { width: 140rpx; height: 140rpx; border-radius: 12rpx; margin-right: 18rpx; background: var(--tea-light); }
.c-name { font-size: 28rpx; font-weight: 700; color: var(--tea-deep); margin-bottom: 8rpx; }
.stepper { border: 1rpx solid var(--gold-line); border-radius: 8rpx; overflow: hidden; }
.st-btn { width: 56rpx; text-align: center; font-size: 28rpx; color: var(--tea-deep); background: var(--tea-light); padding: 6rpx 0; }
.st-num { min-width: 60rpx; text-align: center; font-size: 26rpx; }
.c-del { position: absolute; right: 16rpx; top: 12rpx; color: var(--ink-soft); font-size: 26rpx; padding: 8rpx; }
.c-bar {
  position: fixed; left: 0; right: 0; bottom: 0; display: flex; align-items: center;
  background: var(--paper-card); border-top: 1rpx solid var(--gold-line);
  padding: 16rpx 24rpx calc(env(safe-area-inset-bottom) + 16rpx);
}
/* #ifdef H5 */
/* H5 的 tabBar 是 DOM 悬浮层，底栏需抬高避让；小程序端 tabBar 原生占底，无需处理 */
.c-bar { bottom: var(--window-bottom, 50px); }
/* #endif */
</style>
