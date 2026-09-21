<template>
  <view class="paper-texture mine">
    <view class="m-head">
      <view class="mh-card tea-card">
        <view class="mh-avatar">茶</view>
        <view class="grow">
          <view class="mh-nick">{{ p.user ? p.user.nickname : '茶客' }}</view>
          <view class="muted">{{ p.user ? '与茶结缘的第 ' + days + ' 天' : '' }}</view>
        </view>
        <view class="seal mh-seal">缘</view>
      </view>
    </view>

    <view class="page-pad">
      <view class="ord-card tea-card">
        <view class="row-between oc-head" @click="toOrders('')">
          <text class="oc-title">我的茶单</text><text class="muted">全部 ›</text>
        </view>
        <view class="oc-grid">
          <view class="oc-cell" @click="toOrders('pending')">
            <text class="oc-num">{{ c.pending || 0 }}</text><text class="oc-t">待付款</text>
          </view>
          <view class="oc-cell" @click="toOrders('paid')">
            <text class="oc-num">{{ c.paid || 0 }}</text><text class="oc-t">待发货</text>
          </view>
          <view class="oc-cell" @click="toOrders('shipped')">
            <text class="oc-num">{{ c.shipped || 0 }}</text><text class="oc-t">待收货</text>
          </view>
          <view class="oc-cell" @click="toOrders('completed')">
            <text class="oc-num">{{ c.completed || 0 }}</text><text class="oc-t">已完成</text>
          </view>
        </view>
      </view>

      <view class="menu tea-card" style="margin-top:22rpx">
        <view class="mn-row" @click="to('/pages/address/address')"><text class="mn-ic">宅</text><text class="grow">收货地址</text><text class="mn-ar">›</text></view>
        <view class="mn-row" @click="to('/pages/coupons/coupons')"><text class="mn-ic">券</text><text class="grow">优惠券包</text><text class="mn-badge" v-if="c.coupons">{{ c.coupons }}</text><text class="mn-ar">›</text></view>
        <view class="mn-row" @click="to('/pages/articles/articles')"><text class="mn-ic">识</text><text class="grow">茶事知微</text><text class="mn-ar">›</text></view>
        <view class="mn-row" @click="to('/pages/about/about')"><text class="mn-ic">铺</text><text class="grow">关于一叶春秋</text><text class="mn-ar">›</text></view>
      </view>

      <view class="menu tea-card" style="margin-top:22rpx">
        <view class="mn-row" @click="toTab('/pages/fav/fav')"><text class="mn-ic">藏</text><text class="grow">藏茶阁</text><text class="mn-badge" v-if="c.favorites">{{ c.favorites }}</text><text class="mn-ar">›</text></view>
        <view class="mn-row" @click="toTab('/pages/cart/cart')"><text class="mn-ic">篮</text><text class="grow">茶篮</text><text class="mn-badge" v-if="c.cart">{{ c.cart }}</text><text class="mn-ar">›</text></view>
      </view>
      <view class="m-foot">— 且将新火试新茶 —</view>
    </view>
    <view class="safe-bottom"></view>
  </view>
</template>

<script>
import { api } from "../../utils/api.js";

export default {
  data() { return { p: {}, }; },
  computed: {
    c() { return this.p.counts || {}; },
    days() {
      if (!this.p.user || !this.p.user.created_at) return 1;
      const d = Math.floor((Date.now() - new Date(this.p.user.created_at.replace(" ", "T")).getTime()) / 86400000);
      return Math.max(d, 1);
    },
  },
  onShow() { this.load(); },
  methods: {
    async load() {
      try { this.p = await api.profile(); }
      catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    to(url) { uni.navigateTo({ url }); },
    toTab(url) { uni.switchTab({ url }); },
    toOrders(status) { uni.navigateTo({ url: `/pages/orders/orders?status=${status}` }); },
  },
};
</script>

<style scoped>
.m-head { padding: 24rpx 24rpx 0; }
.mh-card { display: flex; align-items: center; padding: 30rpx 26rpx; position: relative; overflow: hidden; }
.mh-card::before {
  content: ""; position: absolute; right: -40rpx; top: -40rpx; width: 200rpx; height: 200rpx;
  border-radius: 50%; background: radial-gradient(rgba(200, 161, 101, 0.25), transparent 70%);
}
.mh-avatar {
  width: 100rpx; height: 100rpx; border-radius: 50%; background: var(--tea);
  color: #fffdf6; font-size: 44rpx; display: flex; align-items: center; justify-content: center;
  margin-right: 22rpx; border: 3rpx solid var(--gold);
}
.mh-nick { font-size: 34rpx; font-weight: 700; color: var(--tea-deep); letter-spacing: 3rpx; }
.mh-seal { position: absolute; right: 26rpx; bottom: 24rpx; }
.oc-head { padding: 22rpx 24rpx 6rpx; }
.oc-title { font-size: 30rpx; font-weight: 700; color: var(--tea-deep); letter-spacing: 3rpx; }
.oc-grid { display: flex; padding: 10rpx 0 26rpx; }
.oc-cell { flex: 1; display: flex; flex-direction: column; align-items: center; }
.oc-num { font-size: 38rpx; font-weight: 700; color: var(--cinnabar); }
.oc-t { font-size: 23rpx; color: var(--ink-soft); margin-top: 4rpx; }
.menu { padding: 8rpx 24rpx; }
.mn-row { display: flex; align-items: center; padding: 26rpx 0; border-bottom: 1rpx dashed var(--gold-line); }
.mn-row:last-child { border-bottom: none; }
.mn-ic {
  width: 48rpx; height: 48rpx; border-radius: 8rpx; background: var(--tea-light);
  color: var(--tea-deep); font-size: 24rpx; display: flex; align-items: center; justify-content: center;
  margin-right: 20rpx; font-weight: 700;
}
.mn-ar { color: var(--gold); font-size: 30rpx; }
.mn-badge {
  background: var(--cinnabar); color: #fffdf6; font-size: 20rpx; min-width: 32rpx; height: 32rpx;
  border-radius: 16rpx; display: flex; align-items: center; justify-content: center; padding: 0 8rpx; margin-right: 12rpx;
}
.m-foot { text-align: center; color: var(--gold); font-size: 21rpx; letter-spacing: 6rpx; padding: 46rpx 0 10rpx; }
</style>
