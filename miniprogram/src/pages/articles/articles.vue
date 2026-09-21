<template>
  <view class="paper-texture arts">
    <view class="sec-head">
      <view class="sh-line"></view>
      <text class="sh-title">茶事知微</text>
      <text class="sh-sub">泡茶 · 藏茶 · 茶理</text>
    </view>
    <view class="page-pad">
      <view class="tea-card art" v-for="a in articles" :key="a.id" @click="open(a.id)">
        <image class="art-img" :src="a.cover" mode="aspectFill" />
        <view class="art-body">
          <view class="art-title">{{ a.title }}</view>
          <view class="muted ellipsis-2" style="margin:8rpx 0 12rpx">{{ a.summary }}</view>
          <view class="row-between">
            <text class="tag">{{ a.tag }}</text>
            <text class="muted">{{ (a.created_at || '').slice(0, 10) }}</text>
          </view>
        </view>
      </view>
      <view v-if="!articles.length" class="empty"><text class="e-mark">◌</text><text class="e-text">墨迹未干</text></view>
    </view>
  </view>
</template>

<script>
import { api } from "../../utils/api.js";

export default {
  data() { return { articles: [] }; },
  onShow() {
    api.articles().then((j) => (this.articles = j.articles)).catch((e) => uni.showToast({ title: e.message, icon: "none" }));
  },
  methods: {
    open(id) { uni.navigateTo({ url: `/pages/article/article?id=${id}` }); },
  },
};
</script>

<style scoped>
.arts { min-height: 100vh; }
.art { display: flex; margin-bottom: 24rpx; overflow: hidden; }
.art-img { width: 220rpx; height: 200rpx; flex-shrink: 0; background: var(--tea-light); }
.art-body { flex: 1; padding: 22rpx 24rpx; }
.art-title { font-size: 29rpx; font-weight: 700; color: var(--tea-deep); line-height: 1.5; }
</style>
