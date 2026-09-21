<template>
  <view class="paper-texture market">
    <view class="mk-top">
      <view class="hd-search row" @click="toSearch">
        <text class="hs-icon">⌕</text>
        <text class="hs-ph">在茶市中寻一味…</text>
      </view>
      <view class="sort-bar row">
        <text v-for="s in sorts" :key="s.v" :class="['sb', sort === s.v ? 'sb-on' : '']" @click="setSort(s.v)">{{ s.t }}</text>
      </view>
    </view>
    <view class="mk-body">
      <scroll-view class="mk-side" scroll-y>
        <view :class="['ms-cell', cat === '' ? 'ms-on' : '']" @click="setCat('')">
          <text class="ms-t">全部</text><text class="ms-e">ALL</text>
        </view>
        <view v-for="c in categories" :key="c.slug" :class="['ms-cell', cat === c.slug ? 'ms-on' : '']" @click="setCat(c.slug)">
          <text class="ms-t">{{ c.name }}</text><text class="ms-e">{{ c.en }}</text>
        </view>
      </scroll-view>
      <scroll-view class="mk-main" scroll-y @scrolltolower="loadMore">
        <view class="two-col">
          <goods-card v-for="g in goods" :key="g.id" :goods="g" />
        </view>
        <view v-if="!goods.length" class="empty"><text class="e-mark">◌</text><text class="e-text">此味未寻得</text></view>
        <view v-else-if="finished" class="mk-end">— 茶尽于此 · 共 {{ total }} 味 —</view>
      </scroll-view>
    </view>
  </view>
</template>

<script>
import { api } from "../../utils/api.js";
import GoodsCard from "../../components/GoodsCard.vue";

export default {
  components: { GoodsCard },
  data() {
    return {
      categories: [], goods: [], total: 0, cat: "", sort: "",
      offset: 0, finished: false,
      sorts: [
        { v: "", t: "综合" }, { v: "sales", t: "人气" },
        { v: "price_asc", t: "价低" }, { v: "price_desc", t: "价高" }, { v: "new", t: "最新" },
      ],
    };
  },
  onShow() {
    const want = uni.getStorageSync("market_cat");
    if (want !== "" && want !== undefined) {
      uni.removeStorageSync("market_cat");
      this.cat = want;
    }
    this.init();
  },
  methods: {
    async init() {
      try {
        if (!this.categories.length) this.categories = (await api.categories()).categories;
      } catch (e) { /* tab 冷启动时可能未登录完成,load 里再兜 */ }
      this.reload();
    },
    async reload() {
      this.offset = 0; this.finished = false; this.goods = [];
      await this.load();
    },
    async load() {
      if (this.finished) return;
      try {
        const j = await api.goodsList(this.cat, "", this.sort, this.offset, 10);
        this.goods = this.goods.concat(j.goods);
        this.total = j.total;
        this.offset += j.goods.length;
        if (this.offset >= j.total || !j.goods.length) this.finished = true;
      } catch (e) {
        uni.showToast({ title: e.message, icon: "none" });
      }
    },
    loadMore() { this.load(); },
    setCat(c) { this.cat = c; this.reload(); },
    setSort(s) { this.sort = s; this.reload(); },
    toSearch() { uni.navigateTo({ url: "/pages/search/search" }); },
  },
};
</script>

<style scoped>
.market { height: 100vh; display: flex; flex-direction: column; }
.mk-top { padding: 16rpx 24rpx 0; }
.hd-search { height: 64rpx; border-radius: 32rpx; background: var(--paper-card); border: 1rpx solid var(--gold-line); padding: 0 24rpx; color: var(--ink-soft); }
.hs-icon { font-size: 30rpx; margin-right: 10rpx; color: var(--tea); }
.hs-ph { font-size: 24rpx; }
.sort-bar { margin: 16rpx 4rpx 4rpx; }
.sb { font-size: 24rpx; color: var(--ink-soft); margin-right: 34rpx; padding-bottom: 6rpx; }
.sb-on { color: var(--tea-deep); font-weight: 700; border-bottom: 4rpx solid var(--gold); }
.mk-body { flex: 1; display: flex; overflow: hidden; }
.mk-side { width: 158rpx; height: 100%; background: rgba(238, 242, 234, 0.6); }
.ms-cell { padding: 26rpx 0; display: flex; flex-direction: column; align-items: center; color: var(--ink-soft); }
.ms-t { font-size: 27rpx; letter-spacing: 2rpx; }
.ms-e { font-size: 14rpx; letter-spacing: 1rpx; opacity: 0.7; }
.ms-on { background: var(--paper); color: var(--tea-deep); font-weight: 700; border-left: 6rpx solid var(--tea); }
.ms-on .ms-t { color: var(--tea-deep); }
.mk-main { flex: 1; height: 100%; padding: 18rpx 18rpx 40rpx 12rpx; }
.two-col { display: flex; flex-wrap: wrap; gap: 0 14rpx; }
.two-col .gcard { width: calc(50% - 7rpx); }
.gcard-img { height: 210rpx; }
.mk-end { text-align: center; color: var(--gold); font-size: 20rpx; letter-spacing: 4rpx; padding: 26rpx 0; }
</style>
