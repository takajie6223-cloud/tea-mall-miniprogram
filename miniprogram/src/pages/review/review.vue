<template>
  <view class="paper-texture review">
    <view class="page-pad" style="padding-top:26rpx">
      <view class="rv-card tea-card" v-for="(it, i) in picked" :key="i" @click="select(i)">
        <view :class="['rv-radio', sel === i ? 'rv-on' : '']">✓</view>
        <image class="rv-img" :src="it.image" mode="aspectFill" />
        <view class="grow">
          <view class="ellipsis" style="font-weight:700">{{ it.name }}</view>
          <text class="muted">{{ it.spec_name }} · 饮毕一盏</text>
        </view>
      </view>

      <view class="sec-head" style="padding-left:0"><view class="sh-line"></view><text class="sh-title">品第</text></view>
      <view class="tea-card stars-box">
        <text class="star" v-for="n in 5" :key="n" @click="stars = n">{{ n <= stars ? '★' : '☆' }}</text>
        <text class="star-word">{{ words[stars - 1] }}</text>
      </view>

      <view class="sec-head" style="padding-left:0"><view class="sh-line"></view><text class="sh-title">一盏之言</text></view>
      <view class="tea-card" style="padding:20rpx 24rpx">
        <textarea class="rv-input" v-model="content" maxlength="200"
          placeholder="香如何、汤如何、回甘几许?写与后来人参考。" />
        <text class="muted" style="text-align:right">{{ content.length }}/200</text>
      </view>

      <view class="btn-seal submit" @click="submit">呈 上 评 鉴</view>
    </view>
  </view>
</template>

<script>
import { api } from "../../utils/api.js";

export default {
  data() {
    return {
      picked: [], sel: 0, stars: 5, content: "", oid: "",
      words: ["涩如窗外雨", "平淡亦无过", "入口已知好", "香留齿颊间", "此味世应稀"],
    };
  },
  async onLoad(q) {
    this.oid = q.oid;
    try {
      const o = await api.orderDetail(q.oid);
      this.picked = o.items || [];
    } catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
  },
  methods: {
    select(i) { this.sel = i; },
    async submit() {
      if (!this.picked.length) return;
      if (!this.content.trim()) return uni.showToast({ title: "留下只言片语", icon: "none" });
      try {
        await api.reviewAdd({
          goods_id: this.picked[this.sel].goods_id,
          order_id: this.oid, stars: this.stars, content: this.content,
        });
        uni.showToast({ title: "评鉴已录", icon: "none" });
        setTimeout(() => uni.navigateBack(), 600);
      } catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
  },
};
</script>

<style scoped>
.rv-card { display: flex; align-items: center; padding: 20rpx 22rpx; margin-bottom: 16rpx; }
.rv-radio {
  width: 36rpx; height: 36rpx; border-radius: 50%; border: 2rpx solid var(--gold);
  color: transparent; font-size: 22rpx; display: flex; align-items: center; justify-content: center; margin-right: 16rpx;
}
.rv-on { background: var(--tea); border-color: var(--tea); color: #fffdf6; }
.rv-img { width: 90rpx; height: 90rpx; border-radius: 10rpx; margin-right: 16rpx; background: var(--tea-light); }
.stars-box { display: flex; align-items: center; padding: 30rpx 26rpx; }
.star { font-size: 56rpx; color: var(--gold); margin-right: 18rpx; }
.star-word { font-size: 26rpx; color: var(--cinnabar); margin-left: 12rpx; letter-spacing: 2rpx; }
.rv-input { width: 100%; height: 200rpx; font-size: 27rpx; line-height: 1.8; }
.submit { margin-top: 40rpx; letter-spacing: 8rpx; }
</style>
