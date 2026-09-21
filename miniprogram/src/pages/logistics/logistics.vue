<template>
  <view class="paper-texture logi">
    <view v-if="!logi" class="empty" style="padding-top:200rpx"><text class="e-mark">◌</text><text class="e-text">驿站信息未归</text></view>
    <block v-else>
      <view class="lg-hero">
        <view class="row-between">
          <view class="col">
            <text class="lg-company">{{ logi.company }}</text>
            <text class="lg-no">运单号 {{ logi.tracking_no }}</text>
          </view>
          <view class="lg-stamp">{{ logi.status }}</view>
        </view>
      </view>
      <view class="page-pad" style="padding-top:30rpx">
        <view class="tea-card tl" :class="i === 0 ? 'tl-now' : ''" v-for="(e, i) in logi.events" :key="e.seq">
          <view class="tl-left">
            <view class="tl-dot"></view>
            <view v-if="i < logi.events.length - 1" class="tl-line"></view>
          </view>
          <view class="grow" style="padding-bottom:8rpx">
            <view class="row-between">
              <text class="tl-st">{{ e.status }}</text>
              <text class="muted">{{ e.time }}</text>
            </view>
            <view class="tl-desc">{{ e.desc }}</view>
          </view>
        </view>
        <view class="lg-tip muted">山水迢迢，好茶不怕晚。轨迹每过一分钟前进一站（演示节奏）。</view>
      </view>
    </block>
  </view>
</template>

<script>
import { api } from "../../utils/api.js";

export default {
  data() { return { logi: null, id: "", timer: null }; },
  onLoad(q) {
    this.id = q.id;
    this.load();
    this.timer = setInterval(() => this.load(true), 15000);
  },
  onUnload() { clearInterval(this.timer); },
  methods: {
    async load(quiet) {
      try { this.logi = await api.logistics(this.id); }
      catch (e) { if (!quiet) uni.showToast({ title: e.message, icon: "none" }); }
    },
  },
};
</script>

<style scoped>
.logi { min-height: 100vh; }
.lg-hero { background: linear-gradient(135deg, var(--tea), var(--tea-deep)); padding: 40rpx 34rpx; }
.lg-company { color: #fffdf6; font-size: 34rpx; font-weight: 700; letter-spacing: 4rpx; }
.lg-no { color: rgba(255, 253, 246, 0.8); font-size: 23rpx; margin-top: 8rpx; letter-spacing: 1rpx; }
.lg-stamp {
  border: 3rpx solid rgba(255, 253, 246, 0.9); color: #fffdf6; font-size: 26rpx; font-weight: 700;
  padding: 12rpx 22rpx; border-radius: 10rpx; transform: rotate(6deg); letter-spacing: 4rpx;
}
.tl { display: flex; padding: 24rpx 22rpx; margin-bottom: 0; border-radius: 0; border-bottom: none; }
.tl:first-of-type { border-radius: 16rpx 16rpx 0 0; }
.tl:last-of-type { border-radius: 0 0 16rpx 16rpx; border-bottom: 1rpx solid var(--gold-line); }
.tl-left { width: 44rpx; display: flex; flex-direction: column; align-items: center; }
.tl-dot { width: 18rpx; height: 18rpx; border-radius: 50%; border: 3rpx solid var(--gold); background: var(--paper-card); margin-top: 8rpx; }
.tl-line { flex: 1; width: 2rpx; background: var(--gold-line); margin: 6rpx 0; }
.tl-now .tl-dot { background: var(--cinnabar); border-color: var(--cinnabar); box-shadow: 0 0 0 6rpx rgba(176, 58, 46, 0.15); }
.tl-st { font-size: 27rpx; font-weight: 700; color: var(--tea-deep); }
.tl-now .tl-st { color: var(--cinnabar); }
.tl-desc { font-size: 25rpx; color: var(--ink-soft); line-height: 1.7; margin-top: 6rpx; }
.lg-tip { text-align: center; padding: 30rpx 40rpx; line-height: 1.8; }
</style>
