<template>
  <view class="paper-texture article" v-if="a">
    <image class="at-cover" :src="a.cover" mode="aspectFill" />
    <view class="page-pad" style="padding-top:30rpx">
      <view class="at-title">{{ a.title }}</view>
      <view class="row" style="margin:12rpx 0 26rpx">
        <text class="tag">{{ a.tag }}</text>
        <text class="muted" style="margin-left:14rpx">{{ (a.created_at || '').slice(0, 10) }} · 一叶春秋茶事</text>
      </view>
      <view class="ink-divider" style="margin:0 0 26rpx"></view>

      <block v-for="(b, i) in blocks" :key="i">
        <view v-if="b.t === 'h2'" class="b-h2"><view class="bh2-mark"></view><text>{{ b.text }}</text></view>
        <view v-else-if="b.t === 'h3'" class="b-h3">{{ b.text }}</view>
        <view v-else-if="b.t === 'p'" class="b-p"><text v-for="(s, j) in b.segs" :key="j" :class="s.b ? 'bold' : ''">{{ s.x }}</text></view>
        <view v-else-if="b.t === 'quote'" class="b-quote">
          <text v-for="(s, j) in b.segs" :key="j" :class="s.b ? 'bold' : ''">{{ s.x }}</text>
        </view>
        <view v-else-if="b.t === 'ul'" class="b-ul">
          <view class="li" v-for="(item, j) in b.items" :key="j">
            <text class="li-dot">◦</text>
            <text class="grow"><text v-for="(s, k) in item" :key="k" :class="s.b ? 'bold' : ''">{{ s.x }}</text></text>
          </view>
        </view>
        <view v-else-if="b.t === 'table'" class="b-table">
          <view class="tr" :class="{ 'tr-head': ri === 0 }" v-for="(row, ri) in b.rows" :key="ri">
            <view class="td" v-for="(cell, ci) in row" :key="ci">
              <text v-for="(s, k) in cell" :key="k" :class="[s.b ? 'bold' : '', ri === 0 ? 'th' : '']">{{ s.x }}</text>
            </view>
          </view>
        </view>
      </block>
      <view class="at-foot">— 知味者,共饮一杯 —</view>
    </view>
  </view>
</template>

<script>
import { api } from "../../utils/api.js";

function inline(text) {
  // 按 ** 奇偶切段,奇数段加粗;` 反引号直接剥掉
  return text.split("**")
    .map((x, i) => ({ x: x.replace(/`/g, ""), b: i % 2 === 1 }))
    .filter((s) => s.x);
}

export default {
  data() { return { a: null, blocks: [] }; },
  onLoad(q) {
    api.article(q.id).then((j) => {
      this.a = j;
      this.blocks = this.parse(j.body || "");
    }).catch((e) => uni.showToast({ title: e.message, icon: "none" }));
  },
  methods: {
    parse(md) {
      const out = [];
      let table = null;
      for (const line of md.split("\n")) {
        const l = line.trim();
        if (l.startsWith("|")) {
          const cells = l.split("|").slice(1, -1).map((c) => inline(c.trim()));
          if (/^[\s|:-]+$/.test(l)) continue;
          if (!table) { table = { t: "table", rows: [] }; out.push(table); }
          table.rows.push(cells);
          continue;
        }
        table = null;
        if (!l) continue;
        if (l.startsWith("### ")) out.push({ t: "h3", text: l.slice(4) });
        else if (l.startsWith("## ")) out.push({ t: "h2", text: l.slice(3) });
        else if (l.startsWith("> ")) out.push({ t: "quote", segs: inline(l.slice(2)) });
        else if (l.startsWith("- ")) out.push({ t: "ul", items: [inline(l.slice(2))] });
        else if (/^\d+\.\s/.test(l)) out.push({ t: "ul", items: [inline(l.replace(/^\d+\.\s/, ""))] });
        else out.push({ t: "p", segs: inline(l) });
      }
      // 合并相邻 ul
      const merged = [];
      for (const b of out) {
        if (b.t === "ul" && merged.length && merged[merged.length - 1].t === "ul")
          merged[merged.length - 1].items.push(...b.items);
        else merged.push(b);
      }
      return merged;
    },
  },
};
</script>

<style scoped>
.article { min-height: 100vh; padding-bottom: 60rpx; }
.at-cover { width: 100%; height: 380rpx; background: var(--tea-light); }
.at-title { font-size: 40rpx; font-weight: 700; color: var(--tea-deep); line-height: 1.5; letter-spacing: 2rpx; }
.b-h2 { display: flex; align-items: center; font-size: 31rpx; font-weight: 700; color: var(--tea-deep); margin: 38rpx 0 16rpx; letter-spacing: 2rpx; }
.bh2-mark { width: 8rpx; height: 30rpx; background: var(--cinnabar); border-radius: 4rpx; margin-right: 14rpx; }
.b-h3 { font-size: 28rpx; font-weight: 700; color: var(--tea); margin: 28rpx 0 12rpx; }
.b-p { font-size: 27rpx; line-height: 1.95; color: #3c3931; margin-bottom: 18rpx; text-align: justify; }
.b-quote {
  border-left: 6rpx solid var(--gold); background: rgba(200, 161, 101, 0.09);
  padding: 18rpx 22rpx; font-size: 26rpx; color: #6b5b38; margin: 20rpx 0; line-height: 1.8;
}
.b-ul { margin-bottom: 18rpx; }
.li { display: flex; padding: 8rpx 0; font-size: 27rpx; line-height: 1.8; color: #3c3931; }
.li-dot { color: var(--tea); margin-right: 12rpx; }
.b-table { border: 1rpx solid var(--gold-line); border-radius: 12rpx; overflow: hidden; margin: 20rpx 0; }
.tr { display: flex; border-bottom: 1rpx dashed var(--gold-line); }
.tr:last-child { border-bottom: none; }
.tr-head { background: var(--tea-light); }
.td { flex: 1; padding: 16rpx 18rpx; font-size: 25rpx; border-right: 1rpx dashed var(--gold-line); }
.td:last-child { border-right: none; }
.th { font-weight: 700; color: var(--tea-deep); }
.bold { font-weight: 700; color: var(--tea-deep); }
.at-foot { text-align: center; color: var(--gold); font-size: 21rpx; letter-spacing: 6rpx; padding: 60rpx 0 10rpx; }
</style>
