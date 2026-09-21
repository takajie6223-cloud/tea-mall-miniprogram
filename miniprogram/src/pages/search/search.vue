<template>
  <view class="paper-texture search">
    <view class="s-bar row">
      <view class="s-input-wrap">
        <input class="s-input" v-model="kw" placeholder="茶名 / 产地 / 风味，如 枣香、西湖"
               confirm-type="search" focus @confirm="doSearch" />
      </view>
      <text class="s-go" @click="doSearch">寻茶</text>
    </view>

    <block v-if="!searched">
      <view class="sec-head"><view class="sh-line"></view><text class="sh-title">热搜茶事</text></view>
      <view class="chips page-pad">
        <text class="chip tea-card" v-for="w in hotWords" :key="w" @click="pick(w)">{{ w }}</text>
      </view>
      <block v-if="history.length">
        <view class="sec-head">
          <view class="sh-line"></view><text class="sh-title">寻茶足迹</text>
          <text class="sh-more" @click="clearHistory">清空</text>
        </view>
        <view class="chips page-pad">
          <text class="chip tea-card" v-for="w in history" :key="w" @click="pick(w)">{{ w }}</text>
        </view>
      </block>
    </block>

    <block v-else>
      <view class="page-pad two-col" style="padding-top:20rpx">
        <goods-card v-for="g in goods" :key="g.id" :goods="g" />
      </view>
      <view v-if="!goods.length" class="empty"><text class="e-mark">◌</text><text class="e-text">未寻得此味，换个词试试</text></view>
    </block>
  </view>
</template>

<script>
import { api } from "../../utils/api.js";
import GoodsCard from "../../components/GoodsCard.vue";

const KEY = "search_history";

export default {
  components: { GoodsCard },
  data() {
    return {
      kw: "", goods: [], searched: false, history: [],
      hotWords: ["明前", "枣香", "兰花香", "松烟", "古树", "茉莉", "龙珠", "回甘"],
    };
  },
  onLoad(q) {
    this.history = uni.getStorageSync(KEY) || [];
    if (q && q.kw) { this.kw = q.kw; this.doSearch(); }
  },
  methods: {
    pick(w) { this.kw = w; this.doSearch(); },
    async doSearch() {
      const kw = this.kw.trim();
      if (!kw) return;
      const h = this.history.filter((x) => x !== kw);
      h.unshift(kw);
      this.history = h.slice(0, 8);
      uni.setStorageSync(KEY, this.history);
      try {
        this.goods = (await api.goodsList("", kw, "", 0, 20)).goods;
        this.searched = true;
      } catch (e) {
        uni.showToast({ title: e.message, icon: "none" });
      }
    },
    clearHistory() { uni.removeStorageSync(KEY); this.history = []; },
  },
};
</script>

<style scoped>
.s-bar { padding: 20rpx 24rpx; }
.s-input-wrap { flex: 1; background: var(--paper-card); border: 1rpx solid var(--gold-line); border-radius: 34rpx; padding: 0 26rpx; height: 66rpx; display: flex; align-items: center; }
.s-input { flex: 1; font-size: 26rpx; }
.s-go { margin-left: 20rpx; color: var(--tea-deep); font-size: 28rpx; font-weight: 700; letter-spacing: 4rpx; }
.chips { display: flex; flex-wrap: wrap; gap: 16rpx; }
.chip { padding: 12rpx 26rpx; font-size: 25rpx; color: var(--tea-deep); border-radius: 30rpx; }
.two-col { display: flex; flex-wrap: wrap; gap: 0 18rpx; }
.two-col .gcard { width: calc(50% - 9rpx); }
</style>
