<template>
  <view class="paper-texture about">
    <view class="ab-center">
      <view class="ab-seal">茶</view>
      <view class="ab-name">一 叶 春 秋</view>
      <view class="ab-en">YI YE CHUN QIU · SINCE 2026</view>
    </view>
    <view class="page-pad">
      <view class="tea-card ab-sec">
        <view class="ab-h">铺 规</view>
        <view class="ab-p">本店为本地体验版茶铺:大模型不掺假,茶叶不含糊。库存、订单、物流皆运行于自家电脑之上,不倚仗任何云端。</view>
        <view class="ab-p">「支付」为演示流程,点下「奉银」即视为成交;「模拟发货」后轨迹每分钟推进一站,六分钟走完全程,便于一览物流全貌。</view>
      </view>
      <view class="tea-card ab-sec">
        <view class="ab-h">说 明</view>
        <view class="ab-p">茶图皆为国风插画,意在神似不在形似;评鉴、销量是演示数据,如有雷同,算你有缘。</view>
        <view class="ab-p">正式经营需企业资质、微信支付的商户进件与备案,本铺暂留山中修行,不下山。</view>
      </view>
      <view class="ab-quote">且将新火试新茶,诗酒趁年华。</view>
      <view class="ab-foot">— 苏 子 瞻 —</view>
    </view>
  </view>
</template>

<script>
export default {};
</script>

<style scoped>
.about { min-height: 100vh; }
.ab-center { display: flex; flex-direction: column; align-items: center; padding: 60rpx 0 30rpx; }
.ab-seal {
  width: 120rpx; height: 120rpx; background: var(--cinnabar); color: #fffdf6; border-radius: 20rpx;
  font-size: 64rpx; display: flex; align-items: center; justify-content: center;
  box-shadow: 0 8rpx 24rpx rgba(176, 58, 46, 0.35); transform: rotate(-4deg);
}
.ab-name { font-size: 44rpx; font-weight: 700; color: var(--tea-deep); margin-top: 30rpx; letter-spacing: 10rpx; }
.ab-en { font-size: 20rpx; color: var(--ink-soft); margin-top: 8rpx; letter-spacing: 3rpx; }
.ab-sec { padding: 30rpx 30rpx 20rpx; margin-bottom: 24rpx; }
.ab-h { font-size: 30rpx; font-weight: 700; color: var(--tea-deep); letter-spacing: 6rpx; margin-bottom: 16rpx; }
.ab-p { font-size: 26rpx; line-height: 1.9; color: #44402f; margin-bottom: 16rpx; text-align: justify; }
.ab-quote { text-align: center; font-size: 30rpx; color: var(--tea); letter-spacing: 6rpx; margin: 50rpx 0 10rpx; }
.ab-foot { text-align: center; font-size: 22rpx; color: var(--gold); letter-spacing: 4rpx; }
</style>
