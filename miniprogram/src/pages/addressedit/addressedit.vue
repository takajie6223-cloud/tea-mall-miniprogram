<template>
  <view class="paper-texture ae">
    <view class="page-pad" style="padding-top:26rpx">
      <view class="tea-card form">
        <view class="fr"><text class="fk">收件人</text><input class="fi" v-model="f.name" placeholder="茶名之上的称呼" /></view>
        <view class="fr"><text class="fk">电话</text><input class="fi" v-model="f.phone" type="tel" placeholder="11 位手机号" maxlength="12" /></view>
        <view class="fr"><text class="fk">省份</text><input class="fi" v-model="f.province" placeholder="如 浙江省" /></view>
        <view class="fr"><text class="fk">城市</text><input class="fi" v-model="f.city" placeholder="如 杭州市" /></view>
        <view class="fr"><text class="fk">区县</text><input class="fi" v-model="f.district" placeholder="如 西湖区" /></view>
        <view class="fr fr-col">
          <text class="fk">详址</text>
          <textarea class="fi ft" v-model="f.detail" placeholder="街道、门牌、院落标记，越细越稳" maxlength="120" />
        </view>
        <view class="fr row-between">
          <text class="fk">设为常用</text>
          <view :class="['tg', f.is_default ? 'tg-on' : '']" @click="f.is_default = !f.is_default"><view class="tg-dot"></view></view>
        </view>
      </view>
      <view class="btn-seal save" @click="save">登 记 此 址</view>
    </view>
  </view>
</template>

<script>
import { api } from "../../utils/api.js";

export default {
  data() { return { id: "", f: { name: "", phone: "", province: "", city: "", district: "", detail: "", is_default: false } }; },
  async onLoad(q) {
    if (q.id) {
      this.id = q.id;
      const lst = (await api.addresses()).addresses;
      const a = lst.find((x) => x.id === q.id);
      if (a) this.f = { ...a, is_default: !!a.is_default };
    }
  },
  methods: {
    async save() {
      try {
        const body = { ...this.f, is_default: !!this.f.is_default };
        await api.addressSave(body, this.id);
        uni.navigateBack();
      } catch (e) {
        uni.showToast({ title: e.message, icon: "none" });
      }
    },
  },
};
</script>

<style scoped>
.form { padding: 8rpx 26rpx; }
.fr { display: flex; align-items: center; padding: 24rpx 0; border-bottom: 1rpx dashed var(--gold-line); }
.fr:last-child { border-bottom: none; }
.fr-col { flex-direction: column; align-items: flex-start; }
.fk { width: 130rpx; color: var(--ink-soft); font-size: 26rpx; letter-spacing: 3rpx; }
.fr-col .fk { margin-bottom: 10rpx; }
.fi { flex: 1; font-size: 27rpx; }
.ft { width: 100%; height: 110rpx; }
.tg { width: 84rpx; height: 46rpx; border-radius: 23rpx; background: #d8d2c2; position: relative; transition: background 0.2s; }
.tg-on { background: var(--tea); }
.tg-dot { position: absolute; top: 4rpx; left: 4rpx; width: 38rpx; height: 38rpx; border-radius: 50%; background: #fffdf6; transition: left 0.2s; }
.tg-on .tg-dot { left: 42rpx; }
.save { margin-top: 36rpx; letter-spacing: 8rpx; }
</style>
