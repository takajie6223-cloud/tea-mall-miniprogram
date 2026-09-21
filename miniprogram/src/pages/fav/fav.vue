<template>
  <view class="paper-texture fav">
    <view class="fav-head row-between">
      <view class="v-title">
        <text class="vt-cn">藏茶阁</text>
        <text class="vt-en">MY TEA COLLECTION</text>
      </view>
      <text class="fh-op" @click="manage = !manage">{{ manage ? '完成' : '管理' }}</text>
    </view>

    <view v-if="!goods.length" class="empty" style="padding-top:180rpx">
      <text class="e-mark">◌</text>
      <text class="e-text">阁中尚空 · 见好茶便藏一盏</text>
      <view class="btn-seal" style="width:300rpx;margin-top:40rpx" @click="goMarket">逛 茶 市</view>
    </view>
    <view class="page-pad two-col" v-else>
      <view class="fav-cell" v-for="g in goods" :key="g.id">
        <goods-card :goods="g" />
        <view v-if="manage" class="fav-del" @click.stop="unfav(g)">移出货阁</view>
      </view>
    </view>
    <view class="safe-bottom"></view>
  </view>
</template>

<script>
import { api } from "../../utils/api.js";
import GoodsCard from "../../components/GoodsCard.vue";

export default {
  components: { GoodsCard },
  data() { return { goods: [], manage: false }; },
  onShow() { this.load(); },
  methods: {
    async load() {
      try { this.goods = (await api.favorites()).goods; }
      catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    async unfav(g) {
      await api.favDel(g.id);
      this.goods = this.goods.filter((x) => x.id !== g.id);
    },
    goMarket() { uni.switchTab({ url: "/pages/market/market" }); },
  },
};
</script>

<style scoped>
.fav { min-height: 100vh; }
.fav-head { padding: 26rpx 30rpx 6rpx; }
.fh-op { font-size: 26rpx; color: var(--tea); border: 1rpx solid var(--tea); border-radius: 24rpx; padding: 6rpx 24rpx; }
.two-col { display: flex; flex-wrap: wrap; gap: 0 18rpx; padding-top: 16rpx; }
.fav-cell { width: calc(50% - 9rpx); position: relative; }
.fav-del {
  position: absolute; right: 10rpx; top: 10rpx; z-index: 2;
  background: var(--cinnabar); color: #fffdf6; font-size: 20rpx;
  padding: 8rpx 16rpx; border-radius: 8rpx;
}
</style>
