<template>
  <view class="gcard tea-card" @click="open">
    <image class="gcard-img" :src="base + goods.image" mode="aspectFill" lazy-load />
    <view class="gcard-body">
      <view class="gcard-name ellipsis">{{ goods.name }}</view>
      <view class="gcard-sub ellipsis">{{ goods.subtitle || goods.origin }}</view>
      <view class="row-between">
        <view class="gcard-price">
          <text class="price"><text class="p-sym">¥</text><text class="p-num">{{ fmt(goods.price) }}</text></text>
          <text v-if="goods.original_price > goods.price" class="price-old">¥{{ fmt(goods.original_price) }}</text>
        </view>
        <text class="gcard-sales">已饮 {{ goods.sales || 0 }}</text>
      </view>
      <view v-if="goods.cut_price" class="gcard-cut">降价 · 藏茶阁可捡漏</view>
    </view>
  </view>
</template>

<script>
import { fmtPrice } from "../utils/api.js";

export default {
  props: { goods: { type: Object, required: true } },
  data() {
    return { base: "" };
  },
  methods: {
    fmt: fmtPrice,
    open() {
      uni.navigateTo({ url: `/pages/goods/goods?id=${this.goods.id}` });
    },
  },
};
</script>

<style scoped>
.gcard { margin-bottom: 20rpx; overflow: hidden; }
.gcard-img { width: 100%; height: 300rpx; display: block; background: var(--tea-light); }
.gcard-body { padding: 16rpx 18rpx 20rpx; }
.gcard-price { min-width: 0; overflow: hidden; white-space: nowrap; }
.gcard-sales { font-size: 20rpx; color: var(--ink-soft); white-space: nowrap; flex-shrink: 0; margin-left: 10rpx; }
.gcard-name { font-size: 28rpx; font-weight: 700; color: var(--tea-deep); }
.gcard-sub { font-size: 22rpx; color: var(--ink-soft); margin: 6rpx 0 12rpx; }
.gcard-cut {
  margin-top: 10rpx;
  font-size: 20rpx;
  color: var(--cinnabar);
  background: rgba(176, 58, 46, 0.07);
  border-radius: 6rpx;
  padding: 4rpx 10rpx;
  display: inline-block;
}
</style>
