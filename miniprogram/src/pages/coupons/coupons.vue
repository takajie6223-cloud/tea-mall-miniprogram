<template>
  <view class="paper-texture coupons">
    <view class="tab-bar row">
      <text :class="['tb', tab === 'shop' ? 'tb-on' : '']" @click="tab = 'shop'">茶铺放券</text>
      <text :class="['tb', tab === 'mine' ? 'tb-on' : '']" @click="tab = 'mine'">我的券包</text>
    </view>

    <view class="page-pad" style="padding-top:26rpx">
      <block v-if="tab === 'shop'">
        <view class="cp tea-card" v-for="c in shop" :key="c.id">
          <view class="cp-left" :class="{ 'cp-off': c.taken }">
            <view class="cp-val"><text style="font-size:24rpx">¥</text>{{ fmt(c.discount) }}</view>
            <view class="cp-cond">满{{ fmt(c.threshold) }}可用</view>
          </view>
          <view class="grow cp-mid">
            <view class="cp-title">{{ c.title }}</view>
            <text class="muted">自领取起 {{ c.valid_days }} 日内有效</text>
          </view>
          <view :class="['cp-btn', c.taken ? 'cp-taken' : '']" @click="take(c)">{{ c.taken ? '已领' : '领取' }}</view>
        </view>
      </block>
      <block v-else>
        <view class="cp tea-card" v-for="c in mine" :key="c.id">
          <view class="cp-left" :class="{ 'cp-off': c.status !== 'unused' }">
            <view class="cp-val"><text style="font-size:24rpx">¥</text>{{ fmt(c.discount) }}</view>
            <view class="cp-cond">满{{ fmt(c.threshold) }}可用</view>
          </view>
          <view class="grow cp-mid">
            <view class="cp-title">{{ c.title }}</view>
            <text class="muted">{{ (c.expire_at || '').slice(0, 10) }} 前有效 · {{ stText(c.status) }}</text>
          </view>
          <view class="cp-btn cp-use" @click="useIt(c)" v-if="c.status === 'unused'">用券</view>
        </view>
        <view v-if="!mine.length" class="empty"><text class="e-mark">◌</text><text class="e-text">券包空空 · 去放券处领几张</text></view>
      </block>
    </view>
  </view>
</template>

<script>
import { api, fmtPrice } from "../../utils/api.js";

export default {
  data() { return { tab: "shop", shop: [], mine: [] }; },
  onShow() { this.load(); },
  methods: {
    fmt: fmtPrice,
    stText(s) { return { unused: "可用", locked: "锁定中", used: "已用" }[s] || s; },
    async load() {
      try {
        this.shop = (await api.coupons()).coupons;
        this.mine = (await api.myCoupons()).coupons;
      } catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    async take(c) {
      if (c.taken) return;
      try {
        await api.takeCoupon(c.id);
        uni.showToast({ title: "券入囊中", icon: "none" });
        this.load();
      } catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    useIt() { uni.switchTab({ url: "/pages/market/market" }); },
  },
};
</script>

<style scoped>
.tab-bar { background: var(--paper-card); border-bottom: 1rpx solid var(--gold-line); }
.tb { flex: 1; text-align: center; padding: 26rpx 0; font-size: 27rpx; color: var(--ink-soft); }
.tb-on { color: var(--tea-deep); font-weight: 700; border-bottom: 4rpx solid var(--gold); }
.cp { display: flex; align-items: center; margin-bottom: 22rpx; overflow: hidden; }
.cp-left {
  width: 190rpx; align-self: stretch; background: linear-gradient(160deg, var(--tea-light), rgba(200, 161, 101, 0.25));
  display: flex; flex-direction: column; align-items: center; justify-content: center;
  border-right: 2rpx dashed var(--gold-line); position: relative;
}
.cp-off { filter: grayscale(0.8); opacity: 0.7; }
.cp-val { font-size: 46rpx; font-weight: 700; color: var(--cinnabar); }
.cp-cond { font-size: 21rpx; color: var(--ink-soft); }
.cp-mid { padding: 22rpx 20rpx; display: flex; flex-direction: column; }
.cp-title { font-size: 27rpx; font-weight: 700; color: var(--tea-deep); margin-bottom: 6rpx; }
.cp-btn {
  margin-right: 22rpx; background: var(--cinnabar); color: #fffdf6; font-size: 24rpx;
  padding: 10rpx 26rpx; border-radius: 26rpx;
}
.cp-taken { background: #cfc9b8; }
.cp-use { background: var(--tea); }
</style>
