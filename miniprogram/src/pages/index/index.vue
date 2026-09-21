<template>
  <view class="paper-texture home">
    <!-- 自定义头部:竖排店招 + 搜索 -->
    <view class="hd" :style="{ paddingTop: statusBar + 'px' }">
      <view class="row">
        <view class="hd-brand">
          <text class="hb-cn">一叶春秋</text>
          <text class="hb-en">YI YE CHUN QIU · TEA HOUSE</text>
        </view>
        <view class="seal hd-seal">茶</view>
      </view>
      <view class="hd-search row" @click="toSearch">
        <text class="hs-icon">⌕</text>
        <text class="hs-ph">寻一味茶 · 试试「明前」「枣香」</text>
      </view>
    </view>

    <view v-if="!home" class="empty"><text class="e-mark">◌</text><text class="e-text">茶山云雾未散，请稍候</text></view>

    <block v-else>
      <!-- 轮播 -->
      <swiper class="banner" circular autoplay :interval="4500" indicator-dots indicator-active-color="#3a5f46">
        <swiper-item v-for="(b, i) in home.banners" :key="i">
          <view class="bn-item">
            <image class="bn-img" :src="b.image" mode="aspectFill" />
            <view class="bn-mask">
              <text class="bn-title">{{ b.title }}</text>
              <text class="bn-sub">{{ b.sub }}</text>
            </view>
          </view>
        </swiper-item>
      </swiper>

      <!-- 六分茶类 -->
      <view class="cat-grid">
        <view class="cat-cell" v-for="c in home.categories" :key="c.id" @click="toMarket(c.slug)">
          <image class="cat-img" :src="c.image" mode="aspectFill" />
          <view class="cat-name">{{ c.name }}</view>
          <view class="cat-en">{{ c.en }}</view>
        </view>
      </view>

      <!-- 节气茶单 -->
      <view class="sec-head">
        <view class="sh-line"></view>
        <text class="sh-title">节气茶单</text>
        <text class="sh-sub ellipsis">{{ home.season.note }}</text>
      </view>
      <view class="season-wrap page-pad">
        <view class="season-card tea-card" v-for="g in home.season.goods" :key="g.id" @click="toGoods(g.id)">
          <image class="sc-img" :src="g.image" mode="aspectFill" />
          <view class="grow">
            <view class="sc-name">{{ g.name }}</view>
            <view class="muted ellipsis">{{ g.subtitle }} · {{ g.origin }}</view>
            <view class="price"><text class="p-sym">¥</text><text class="p-num">{{ fmt(g.price) }}</text></view>
          </view>
          <view class="seal sc-seal">荐</view>
        </view>
      </view>

      <view class="ink-divider"></view>

      <!-- 热销 -->
      <view class="sec-head">
        <view class="sh-line"></view>
        <text class="sh-title">茶市热销</text>
        <text class="sh-sub">杯杯见真章</text>
        <text class="sh-more" @click="toMarket('')">全部 ›</text>
      </view>
      <scroll-view class="hot-scroll" scroll-view-x :show-scrollbar="false">
        <view class="hs-row">
          <view class="hot-card tea-card" v-for="g in home.hot" :key="g.id" @click="toGoods(g.id)">
            <image class="hot-img" :src="g.image" mode="aspectFill" />
            <view class="hp-body">
              <view class="ellipsis" style="font-weight:700">{{ g.name }}</view>
              <view class="row-between" style="margin-top:8rpx">
                <text class="price"><text class="p-sym">¥</text>{{ fmt(g.price) }}</text>
                <text class="tag-gold tag">销 {{ g.sales }}</text>
              </view>
            </view>
          </view>
        </view>
      </scroll-view>

      <!-- 新品 -->
      <view class="sec-head">
        <view class="sh-line"></view>
        <text class="sh-title">新茶上架</text>
        <text class="sh-sub">不时不食</text>
      </view>
      <view class="page-pad two-col">
        <goods-card v-for="g in home.new" :key="g.id" :goods="g" />
      </view>

      <!-- 茶知识 -->
      <view class="sec-head">
        <view class="sh-line"></view>
        <text class="sh-title">茶事知微</text>
        <text class="sh-more" @click="toArticles">更多 ›</text>
      </view>
      <view class="page-pad">
        <view class="art-row tea-card" v-for="a in home.article" :key="a.id" @click="toArticle(a.id)">
          <image class="ar-img" :src="a.cover" mode="aspectFill" />
          <view class="grow">
            <view class="ar-title ellipsis">{{ a.title }}</view>
            <view class="muted ellipsis-2" style="margin-top:6rpx">{{ a.summary }}</view>
            <text class="tag" style="margin-top:8rpx">{{ a.tag }}</text>
          </view>
        </view>
      </view>
      <view class="foot">— 一 期 一 会 · 一 叶 一 春 秋 —</view>
      <view class="safe-bottom"></view>
    </block>
  </view>
</template>

<script>
import { api, fmtPrice } from "../../utils/api.js";
import GoodsCard from "../../components/GoodsCard.vue";

export default {
  components: { GoodsCard },
  data() {
    return { home: null, statusBar: 20 };
  },
  onShow() {
    this.statusBar = (uni.getSystemInfoSync().statusBarHeight || 20) + 4;
    this.load();
  },
  methods: {
    fmt: fmtPrice,
    async load() {
      try {
        this.home = await api.home();
      } catch (e) {
        uni.showToast({ title: "茶山失联: " + e.message, icon: "none" });
      }
    },
    toSearch() { uni.navigateTo({ url: "/pages/search/search" }); },
    toMarket(slug) {
      uni.setStorageSync("market_cat", slug);
      uni.switchTab({ url: "/pages/market/market" });
    },
    toGoods(id) { uni.navigateTo({ url: `/pages/goods/goods?id=${id}` }); },
    toArticles() { uni.navigateTo({ url: "/pages/articles/articles" }); },
    toArticle(id) { uni.navigateTo({ url: `/pages/article/article?id=${id}` }); },
  },
};
</script>

<style scoped>
.home { min-height: 100vh; }
.hd { padding: 0 28rpx 8rpx; }
.hd-brand { flex: 1; display: flex; flex-direction: column; }
.hb-cn { font-size: 46rpx; font-weight: 700; letter-spacing: 14rpx; color: var(--tea-deep); }
.hb-en { font-size: 18rpx; letter-spacing: 3rpx; color: var(--ink-soft); margin-top: 2rpx; }
.hd-seal { width: 64rpx; height: 64rpx; font-size: 34rpx; border-radius: 12rpx; }
.hd-search {
  margin-top: 18rpx; height: 68rpx; border-radius: 34rpx;
  background: var(--paper-card); border: 1rpx solid var(--gold-line);
  padding: 0 26rpx; color: var(--ink-soft);
}
.hs-icon { font-size: 32rpx; margin-right: 12rpx; color: var(--tea); }
.hs-ph { font-size: 24rpx; }

.banner { height: 330rpx; margin: 20rpx 24rpx 6rpx; border-radius: 16rpx; overflow: hidden; border: 1rpx solid var(--gold-line); }
.bn-item { position: relative; width: 100%; height: 100%; }
.bn-img { width: 100%; height: 100%; }
.bn-mask {
  position: absolute; left: 0; right: 0; bottom: 0; padding: 40rpx 26rpx 20rpx;
  background: linear-gradient(180deg, transparent, rgba(43, 43, 43, 0.55));
  display: flex; flex-direction: column;
}
.bn-title { color: #fffdf6; font-size: 34rpx; font-weight: 700; letter-spacing: 6rpx; }
.bn-sub { color: rgba(255, 253, 246, 0.85); font-size: 22rpx; margin-top: 4rpx; }

.cat-grid { display: flex; flex-wrap: wrap; padding: 14rpx 14rpx 0; }
.cat-cell { width: 33.33%; padding: 10rpx; display: flex; flex-direction: column; align-items: center; }
.cat-img { width: 150rpx; height: 150rpx; border-radius: 50%; border: 2rpx solid var(--gold-line); background: var(--tea-light); }
.cat-name { font-size: 26rpx; font-weight: 700; color: var(--tea-deep); margin-top: 8rpx; letter-spacing: 4rpx; }
.cat-en { font-size: 16rpx; color: var(--ink-soft); letter-spacing: 1rpx; }

.season-wrap { display: flex; flex-direction: column; gap: 16rpx; }
.season-card { display: flex; align-items: center; padding: 16rpx; position: relative; }
.sc-img { width: 130rpx; height: 130rpx; border-radius: 12rpx; margin-right: 18rpx; background: var(--tea-light); }
.sc-name { font-size: 28rpx; font-weight: 700; color: var(--tea-deep); }
.sc-seal { position: absolute; right: 18rpx; top: 18rpx; opacity: 0.85; }

.hot-scroll { white-space: nowrap; padding: 0 0 10rpx; }
.hs-row { display: inline-flex; padding: 6rpx 24rpx 0; }
.hot-card { width: 280rpx; margin-right: 18rpx; overflow: hidden; }
.hot-img { width: 100%; height: 210rpx; background: var(--tea-light); }
.hp-body { padding: 14rpx 16rpx 18rpx; font-size: 24rpx; }

.two-col { display: flex; flex-wrap: wrap; gap: 0 18rpx; }
.two-col .gcard { width: calc(50% - 9rpx); }

.art-row { display: flex; padding: 14rpx; margin-bottom: 16rpx; align-items: center; }
.ar-img { width: 150rpx; height: 110rpx; border-radius: 10rpx; margin-right: 18rpx; background: var(--tea-light); }
.ar-title { font-size: 27rpx; font-weight: 700; color: var(--tea-deep); }
.foot { text-align: center; color: var(--gold); font-size: 20rpx; letter-spacing: 6rpx; padding: 40rpx 0 24rpx; }
</style>
