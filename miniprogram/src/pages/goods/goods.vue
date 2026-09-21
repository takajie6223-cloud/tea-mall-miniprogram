<template>
  <view class="paper-texture detail" v-if="g">
    <image class="d-hero" :src="g.image" mode="aspectFill" />
    <view class="d-price-card tea-card">
      <view class="row">
        <view class="grow">
          <text class="price" style="font-size:44rpx"><text class="p-sym">¥</text><text class="p-num" style="font-size:52rpx">{{ fmt(salePrice) }}</text></text>
          <text v-if="g.original_price > salePrice" class="price-old">¥{{ fmt(g.original_price) }}</text>
          <view class="muted" style="margin-top:6rpx">已售 {{ g.sales }} 盏 · 存 {{ g.stock }} 份</view>
        </view>
        <view class="v-title">
          <text class="vt-cn">{{ g.name.slice(0, 4) }}</text>
          <text class="vt-en">{{ g.category }}</text>
        </view>
      </view>
      <view class="d-title">{{ g.name }}</view>
      <view class="d-sub">{{ g.subtitle }}</view>
      <view class="row" style="flex-wrap:wrap;gap:10rpx">
        <text class="tag tag-gold" v-for="t in g.tags" :key="t">{{ t }}</text>
      </view>
    </view>

    <!-- 茶品档案 -->
    <view class="sec-head"><view class="sh-line"></view><text class="sh-title">茶品档案</text><text class="sh-sub">掌柜亲自登记</text></view>
    <view class="page-pad">
      <view class="doc tea-card">
        <view class="doc-row"><text class="dk">产地</text><text class="dv">{{ g.origin }}</text></view>
        <view class="doc-row"><text class="dk">采时</text><text class="dv">{{ g.season }}</text></view>
        <view class="doc-row">
          <text class="dk">发酵</text>
          <view class="df-bar grow">
            <view class="df-fill" :style="{ width: g.ferment + '%' }"></view>
            <text class="df-text">{{ fermentWord(g.ferment) }} · {{ g.ferment }}%</text>
          </view>
        </view>
        <view class="doc-row" v-if="brew.water"><text class="dk">冲泡</text>
          <text class="dv">{{ brew.water }} · {{ brew.tool }} · {{ brew.time }}出汤</text></view>
        <view class="doc-row" v-if="brew.method"><text class="dk">手法</text><text class="dv">{{ brew.method }}</text></view>
      </view>
      <view class="story">
        <text class="seal story-seal">述</text>
        <text class="story-text">{{ g.story }}</text>
      </view>
    </view>

    <view class="ink-divider"></view>

    <!-- 规格 -->
    <view class="sec-head"><view class="sh-line"></view><text class="sh-title">择一分量</text><text class="sh-sub">点选后可直接加篮</text></view>
    <view class="page-pad spec-wrap">
      <view v-for="s in g.specs" :key="s.id" :class="['spec tea-card', specId === s.id ? 'spec-on' : '']" @click="specId = s.id">
        <view class="sp-name">{{ s.name }}</view>
        <view class="price">¥{{ fmt(s.price) }}</view>
        <view class="muted" style="margin-top:4rpx">存 {{ s.stock }}</view>
      </view>
    </view>

    <!-- 评价 -->
    <view class="sec-head">
      <view class="sh-line"></view><text class="sh-title">茶友评鉴</text>
      <text class="sh-sub">{{ g.review_count ? g.review_avg + ' 分 · ' + g.review_count + ' 条' : '虚位以待' }}</text>
    </view>
    <view class="page-pad">
      <view class="rv tea-card" v-for="(r, i) in g.reviews" :key="i">
        <view class="row-between">
          <text class="rv-nick">{{ r.nickname }}</text>
          <text class="rv-stars">{{ '★'.repeat(r.stars) }}{{ '☆'.repeat(5 - r.stars) }}</text>
        </view>
        <view class="rv-text">{{ r.content }}</view>
        <text class="muted">{{ (r.created_at || '').slice(0, 10) }}</text>
      </view>
      <view v-if="!g.reviews.length" class="muted" style="padding:10rpx 4rpx 20rpx">尚无评鉴，饮后可在订单里补一盏之言。</view>
    </view>

    <!-- 关联 -->
    <block v-if="g.related.length">
      <view class="sec-head"><view class="sh-line"></view><text class="sh-title">同茶类·掌柜荐</text></view>
      <scroll-view class="rel-scroll" scroll-x :show-scrollbar="false">
        <view class="rel-row">
          <view class="rel-card tea-card" v-for="r in g.related" :key="r.id" @click="reload(r.id)">
            <image class="rel-img" :src="r.image" mode="aspectFill" />
            <view class="rel-body">
              <view class="ellipsis" style="font-size:24rpx;font-weight:700">{{ r.name }}</view>
              <text class="price" style="font-size:24rpx">¥{{ fmt(r.price) }}</text>
            </view>
          </view>
        </view>
      </scroll-view>
    </block>

    <view style="height:150rpx"></view>
    <!-- 底部操作 -->
    <view class="d-bar">
      <view class="db-fav" @click="toggleFav">
        <text class="dbf-icon">{{ g.favorited ? '♥' : '♡' }}</text>
        <text class="dbf-t">{{ g.favorited ? '已藏' : '藏茶' }}</text>
      </view>
      <view class="btn-ghost db-btn" :class="{ 'btn-disabled': !canBuy }" @click="addCart">入茶篮</view>
      <view class="btn-seal db-btn db-btn-main" @click="buyNow">立即奉茶</view>
    </view>
  </view>
</template>

<script>
import { api, fmtPrice } from "../../utils/api.js";

export default {
  data() {
    return { g: null, specId: "", brew: {} };
  },
  computed: {
    curSpec() {
      if (!this.g) return null;
      return this.g.specs.find((s) => s.id === this.specId) || null;
    },
    salePrice() {
      return this.curSpec ? this.curSpec.price : this.g ? this.g.price : 0;
    },
    canBuy() {
      return !!this.curSpec && this.curSpec.stock > 0;
    },
  },
  onLoad(q) { this.load(q.id); },
  methods: {
    fmt: fmtPrice,
    fermentWord(f) {
      if (f <= 10) return "不发酵 · 鲜";
      if (f <= 25) return "微发酵 · 雅";
      if (f <= 70) return "半发酵 · 香";
      if (f <= 95) return "全发酵 · 甜";
      return "后发酵 · 醇";
    },
    async load(id) {
      try {
        this.g = await api.goodsDetail(id);
        this.brew = this.g.brew || {};
        this.specId = (this.g.specs[0] || {}).id || "";
      } catch (e) {
        uni.showToast({ title: e.message, icon: "none" });
      }
    },
    reload(id) { uni.redirectTo({ url: `/pages/goods/goods?id=${id}` }); },
    async toggleFav() {
      try {
        if (this.g.favorited) { await api.favDel(this.g.id); this.g.favorited = false; }
        else { await api.favAdd(this.g.id); this.g.favorited = true; uni.showToast({ title: "已收入藏茶阁", icon: "none" }); }
      } catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    async addCart() {
      if (!this.curSpec) return;
      try {
        await api.cartAdd(this.g.id, this.curSpec.id, 1);
        uni.showToast({ title: "已入茶篮", icon: "none" });
      } catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    buyNow() {
      if (!this.curSpec) return;
      const q = encodeURIComponent(JSON.stringify([{ goods_id: this.g.id, spec_id: this.curSpec.id, name: this.g.name, spec_name: this.curSpec.name, image: this.g.image, price: this.curSpec.price, qty: 1 }]));
      uni.navigateTo({ url: `/pages/checkout/checkout?items=${q}&source=direct` });
    },
  },
};
</script>

<style scoped>
.detail { min-height: 100vh; }
.d-hero { width: 100%; height: 640rpx; background: var(--tea-light); }
.d-price-card { margin: -60rpx 24rpx 0; position: relative; padding: 26rpx 26rpx 30rpx; border-radius: 20rpx; }
.d-title { font-size: 36rpx; font-weight: 700; color: var(--tea-deep); margin: 18rpx 0 6rpx; letter-spacing: 2rpx; }
.d-sub { font-size: 25rpx; color: var(--ink-soft); margin-bottom: 16rpx; }
.doc { padding: 8rpx 24rpx; }
.doc-row { display: flex; align-items: center; padding: 20rpx 0; border-bottom: 1rpx dashed var(--gold-line); }
.doc-row:last-child { border-bottom: none; }
.dk { width: 96rpx; color: var(--ink-soft); font-size: 24rpx; letter-spacing: 4rpx; }
.dv { font-size: 26rpx; color: var(--ink); }
.df-bar { height: 18rpx; background: var(--tea-light); border-radius: 9rpx; position: relative; overflow: hidden; border: 1rpx solid var(--gold-line); }
.df-fill { height: 100%; background: linear-gradient(90deg, #9dbf8f, var(--tea), #6b4e1f); }
.df-text { position: absolute; right: 10rpx; top: -4rpx; font-size: 18rpx; color: var(--paper-card); mix-blend-mode: difference; }
.story { margin-top: 24rpx; padding: 26rpx; position: relative; }
.story-seal { position: absolute; left: -8rpx; top: -8rpx; }
.story-text { font-size: 27rpx; line-height: 1.9; color: #44402f; text-indent: 2em; }
.spec-wrap { display: flex; flex-wrap: wrap; gap: 18rpx; }
.spec { padding: 20rpx 26rpx; min-width: 190rpx; text-align: center; }
.sp-name { font-size: 26rpx; font-weight: 700; margin-bottom: 8rpx; }
.spec-on { border: 2rpx solid var(--tea); background: var(--tea-light); }
.rv { padding: 20rpx 24rpx; margin-bottom: 16rpx; }
.rv-nick { font-size: 25rpx; font-weight: 700; color: var(--tea-deep); }
.rv-stars { color: var(--gold); font-size: 24rpx; letter-spacing: 4rpx; }
.rv-text { font-size: 26rpx; margin: 10rpx 0 8rpx; line-height: 1.7; }
.rel-scroll { white-space: nowrap; }
.rel-row { display: inline-flex; padding: 4rpx 24rpx 10rpx; }
.rel-card { width: 230rpx; margin-right: 16rpx; overflow: hidden; }
.rel-img { width: 100%; height: 170rpx; background: var(--tea-light); }
.rel-body { padding: 12rpx 14rpx 16rpx; }
.d-bar {
  position: fixed; left: 0; right: 0; bottom: 0; display: flex; align-items: center;
  background: var(--paper-card); border-top: 1rpx solid var(--gold-line);
  padding: 14rpx 24rpx calc(env(safe-area-inset-bottom) + 14rpx); gap: 16rpx;
}
.db-fav { width: 92rpx; display: flex; flex-direction: column; align-items: center; color: var(--cinnabar); }
.dbf-icon { font-size: 36rpx; line-height: 1.1; }
.dbf-t { font-size: 20rpx; }
.db-btn { flex: 1; height: 84rpx; }
.db-btn-main { background: linear-gradient(135deg, var(--cinnabar), #8c2b21); letter-spacing: 8rpx; }
</style>
