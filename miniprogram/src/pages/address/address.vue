<template>
  <view class="paper-texture addr">
    <view class="page-pad" style="padding-top:24rpx">
      <view class="tea-card ar-item" v-for="a in addresses" :key="a.id">
        <view class="grow" @click="pickOne(a)">
          <view class="row">
            <text class="ar-name">{{ a.name }}</text>
            <text class="ar-phone">{{ a.phone }}</text>
            <text v-if="a.is_default" class="tag tag-red">默认</text>
          </view>
          <view class="ar-detail">{{ a.province }}{{ a.city }}{{ a.district }} {{ a.detail }}</view>
        </view>
        <view class="col ar-ops">
          <text class="ar-op" @click="edit(a)">改</text>
          <text class="ar-op ar-del" @click="del(a)">删</text>
        </view>
      </view>
      <view v-if="!addresses.length" class="empty"><text class="e-mark">◌</text><text class="e-text">尚未登记收茶之地</text></view>
      <view class="btn-seal add-btn" @click="add">＋ 登记新址</view>
    </view>
  </view>
</template>

<script>
import { api } from "../../utils/api.js";

export default {
  data() { return { addresses: [], pick: false }; },
  onLoad(q) { this.pick = q.pick === "1"; },
  onShow() { this.load(); },
  methods: {
    async load() {
      try { this.addresses = (await api.addresses()).addresses; }
      catch (e) { uni.showToast({ title: e.message, icon: "none" }); }
    },
    pickOne(a) {
      if (!this.pick) return this.edit(a);
      uni.setStorageSync("picked_address", a);
      uni.navigateBack();
    },
    add() { uni.navigateTo({ url: "/pages/addressedit/addressedit" }); },
    edit(a) { uni.navigateTo({ url: `/pages/addressedit/addressedit?id=${a.id}` }); },
    async del(a) {
      const r = await new Promise((res) =>
        uni.showModal({ title: "注销此址？", content: a.name + " " + a.detail, success: (m) => res(m.confirm) }));
      if (!r) return;
      await api.addressDel(a.id);
      this.load();
    },
  },
};
</script>

<style scoped>
.addr { min-height: 100vh; }
.ar-item { display: flex; align-items: center; padding: 26rpx; margin-bottom: 20rpx; }
.ar-name { font-size: 30rpx; font-weight: 700; margin-right: 16rpx; }
.ar-phone { color: var(--ink-soft); font-size: 25rpx; margin-right: 12rpx; }
.ar-detail { font-size: 25rpx; color: var(--ink-soft); margin-top: 8rpx; max-width: 520rpx; }
.ar-ops { margin-left: 10rpx; }
.ar-op {
  width: 52rpx; height: 52rpx; border-radius: 50%; border: 1rpx solid var(--gold-line);
  display: flex; align-items: center; justify-content: center; font-size: 24rpx; color: var(--tea-deep);
  margin-bottom: 12rpx;
}
.ar-del { color: var(--cinnabar); border-color: rgba(176, 58, 46, 0.4); }
.add-btn { margin-top: 30rpx; letter-spacing: 6rpx; }
</style>
