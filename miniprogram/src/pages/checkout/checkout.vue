<template>
  <view class="paper-texture checkout" v-if="pv">
    <!-- 地址 -->
    <view class="page-pad" style="padding-top:24rpx">
      <view class="tea-card addr" @click="pickAddr">
        <block v-if="addr">
          <view class="row">
            <text class="ad-name">{{ addr.name }}</text>
            <text class="ad-phone">{{ addr.phone }}</text>
            <text v-if="addr.is_default" class="tag tag-red">默认</text>
          </view>
          <view class="ad-detail">{{ addr.province }}{{ addr.city }}{{ addr.district }} {{ addr.detail }}</view>
        </block>
        <view v-else class="ad-empty">＋ 择一处收茶之地</view>
        <text class="mn-ar ad-ar">›</text>
      </view>

      <!-- 明细 -->
      <view class="sec-head" style="padding-left:0"><view class="sh-line"></view><text class="sh-title">茶单</text></view>
      <view class="tea-card" style="padding:8rpx 22rpx">
        <view class="ck-item" v-for="(it, i) in pv.items" :key="i">
          <image class="cki-img" :src="it.image" mode="aspectFill" />
          <view class="grow">
            <view class="ellipsis" style="font-weight:700">{{ it.name }}</view>
            <text class="tag">{{ it.spec_name }}</text>
          </view>
          <view class="col" style="align-items:flex-end">
            <text class="price" style="font-size:26rpx">¥{{ fmt(it.price) }}</text>
            <text class="muted">×{{ it.qty }}</text>
          </view>
        </view>
      </view>

      <!-- 优惠券 -->
      <view class="sec-head" style="padding-left:0"><view class="sh-line"></view><text class="sh-title">优惠</text></view>
      <view class="tea-card cp-row" @click="showCoupons = true">
        <text class="cp-label">优惠券</text>
        <view class="grow row-between">
          <text :class="coupon ? 'cp-picked' : 'muted'">{{ coupon ? coupon.title + ' · 省 ¥' + fmt(pv.discount) : (usableCount ? usableCount + ' 张可入' : '暂无可用') }}</text>
          <text class="mn-ar">›</text>
        </view>
      </view>

      <!-- 备注 -->
      <view class="sec-head" style="padding-left:0"><view class="sh-line"></view><text class="sh-title">留言</text></view>
      <view class="tea-card" style="padding:18rpx 22rpx">
        <textarea class="remark" v-model="remark" placeholder="给掌柜捎句话（如需礼盒袋、忌口提醒）" maxlength="80" />
      </view>

      <view class="tea-card sums">
        <view class="row-between sm-row"><text>茶银</text><text>¥{{ fmt(pv.goods_amount) }}</text></view>
        <view class="row-between sm-row"><text>运费</text><text>{{ pv.freight > 0 ? '¥' + fmt(pv.freight) : '免运费' }}</text></view>
        <view class="row-between sm-row" v-if="pv.discount > 0"><text>券惠</text><text style="color:var(--cinnabar)">-¥{{ fmt(pv.discount) }}</text></view>
        <view class="row-between sm-row total"><text>应付</text><text class="price" style="font-size:38rpx">¥{{ fmt(pv.pay_amount) }}</text></view>
      </view>
    </view>

    <view style="height:140rpx"></view>
    <view class="c-bar">
      <view class="grow">应付 <text class="price" style="font-size:38rpx">¥{{ payText }}</text></view>
      <view class="btn-seal db-main" :class="{ 'btn-disabled': !addr }" @click="submit">奉 银 下 单</view>
    </view>

    <!-- 券弹层 -->
    <view v-if="showCoupons" class="mask" @click="showCoupons = false">
      <view class="sheet" @click.stop>
        <view class="sheet-title">择一张券</view>
        <view class="cp-opt" :class="{ 'cp-on': !couponId }" @click="choose('')">不使用优惠券</view>
        <view class="cp-opt" v-for="c in myCoupons" :key="c.id"
              :class="{ 'cp-on': couponId === c.id, 'cp-off': !usable(c) }"
              @click="choose(c.id)">
          <view class="row-between"><text class="cpo-t">{{ c.title }}</text><text class="cpo-d">-¥{{ fmt(c.discount) }}</text></view>
          <text class="muted">满 {{ fmt(c.threshold) }} 可用 · {{ (c.expire_at || '').slice(0, 10) }} 前</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script>
import { api, fmtPrice } from "../../utils/api.js";

export default {
  data() {
    return { pv: null, addr: null, remark: "", myCoupons: [], couponId: "", showCoupons: false, directItems: null };
  },
  computed: {
    coupon() { return this.myCoupons.find((c) => c.id === this.couponId) || null; },
    payText() { return this.pv ? fmtPrice(this.pv.pay_amount) : "0"; },
    usableCount() {
      if (!this.pv) return 0;
      return this.myCoupons.filter((c) => c.status === "unused" && this.pv.goods_amount >= c.threshold).length;
    },
  },
  async onLoad(q) {
    if (q.items) this.directItems = JSON.parse(decodeURIComponent(q.items));
    if (q.ids) this.cartIds = q.ids.split(",");
    try {
      this.myCoupons = (await api.myCoupons()).coupons;
    } catch (e) { /* noop */ }
    await this.refresh();
    const picked = uni.getStorageSync("picked_address");
    if (picked) { uni.removeStorageSync("picked_address"); this.addr = picked; }
    if (!this.addr) this.addr = (await api.addresses()).addresses.find((a) => a.is_default) || null;
  },
  onShow() {
    const picked = uni.getStorageSync("picked_address");
    if (picked) { uni.removeStorageSync("picked_address"); this.addr = picked; }
  },
  methods: {
    fmt: fmtPrice,
    usable(c) {
      return !!this.pv && c.status === "unused" && this.pv.goods_amount >= c.threshold;
    },
    body() {
      return this.directItems
        ? { source: "direct", ...this.toDirect(this.directItems), user_coupon_id: this.couponId }
        : { item_ids: this.cartIds, user_coupon_id: this.couponId };
    },
    toDirect(items) {
      // 直购只支持单品(详情页按钮一次一味)
      return { goods_id: items[0].goods_id, spec_id: items[0].spec_id, qty: items[0].qty };
    },
    async refresh() {
      try {
        this.pv = await api.orderPreview(this.body());
        if (!this.addr && this.pv.address) this.addr = this.pv.address;
      } catch (e) {
        uni.showToast({ title: e.message, icon: "none" });
      }
    },
    async choose(id) {
      this.couponId = id;
      this.showCoupons = false;
      await this.refresh();
    },
    pickAddr() { uni.navigateTo({ url: "/pages/address/address?pick=1" }); },
    async submit() {
      if (!this.addr) return uni.showToast({ title: "先择收货地址", icon: "none" });
      try {
        const j = await api.orderCreate({ ...this.body(), address_id: this.addr.id, remark: this.remark });
        uni.redirectTo({ url: `/pages/order/order?id=${j.id}&justPaid=0` });
      } catch (e) {
        uni.showToast({ title: e.message, icon: "none" });
      }
    },
  },
};
</script>

<style scoped>
.checkout { min-height: 100vh; }
.addr { padding: 24rpx 26rpx; position: relative; }
.ad-name { font-size: 30rpx; font-weight: 700; margin-right: 16rpx; }
.ad-phone { color: var(--ink-soft); font-size: 25rpx; margin-right: 12rpx; }
.ad-detail { font-size: 25rpx; color: var(--ink-soft); margin-top: 8rpx; }
.ad-empty { color: var(--tea); font-size: 28rpx; letter-spacing: 2rpx; padding: 10rpx 0; }
.ad-ar { position: absolute; right: 22rpx; top: 50%; transform: translateY(-50%); color: var(--gold); }
.ck-item { display: flex; align-items: center; padding: 18rpx 0; border-bottom: 1rpx dashed var(--gold-line); }
.ck-item:last-child { border-bottom: none; }
.cki-img { width: 100rpx; height: 100rpx; border-radius: 10rpx; margin-right: 16rpx; background: var(--tea-light); }
.cp-row { padding: 26rpx; }
.cp-label { font-size: 27rpx; margin-right: 20rpx; }
.cp-picked { color: var(--cinnabar); font-weight: 700; font-size: 26rpx; }
.remark { width: 100%; height: 96rpx; font-size: 26rpx; }
.sums { margin-top: 30rpx; padding: 10rpx 26rpx; }
.sm-row { padding: 18rpx 0; border-bottom: 1rpx dashed var(--gold-line); font-size: 26rpx; }
.sm-row:last-child { border-bottom: none; }
.total { font-weight: 700; }
.c-bar {
  position: fixed; left: 0; right: 0; bottom: 0; display: flex; align-items: center;
  background: var(--paper-card); border-top: 1rpx solid var(--gold-line);
  padding: 16rpx 24rpx calc(env(safe-area-inset-bottom) + 16rpx); font-size: 26rpx;
}
.db-main { width: 280rpx; letter-spacing: 8rpx; }
.mask { position: fixed; inset: 0; background: rgba(43, 43, 43, 0.45); z-index: 20; display: flex; align-items: flex-end; }
.sheet { width: 100%; background: var(--paper); border-radius: 24rpx 24rpx 0 0; padding: 30rpx 30rpx 50rpx; max-height: 70vh; overflow-y: auto; }
.sheet-title { font-size: 30rpx; font-weight: 700; color: var(--tea-deep); text-align: center; margin-bottom: 20rpx; letter-spacing: 4rpx; }
.cp-opt { background: var(--paper-card); border: 1rpx solid var(--gold-line); border-radius: 14rpx; padding: 20rpx 24rpx; margin-bottom: 16rpx; font-size: 26rpx; display: flex; flex-direction: column; }
.cp-on { border: 2rpx solid var(--tea); background: var(--tea-light); }
.cp-off { opacity: 0.45; }
.cpo-t { font-weight: 700; color: var(--tea-deep); }
.cpo-d { color: var(--cinnabar); font-weight: 700; }
</style>
