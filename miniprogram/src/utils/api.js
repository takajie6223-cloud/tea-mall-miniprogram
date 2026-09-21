let base = "http://127.0.0.1:9200"; // 微信模拟器直连；真机小程序改成电脑局域网 IP
// #ifdef H5
base = uni.getStorageSync("tea_base") || `http://${location.hostname}:9200`; // H5 自动跟随访问主机
// #endif
export const BASE_URL = base;

let token = uni.getStorageSync("token") || "";

export function setToken(t) {
  token = t;
  uni.setStorageSync("token", t);
}

/* 401 自愈：旧 token 失效时静默重登一次并重放请求（并发合并，不递归） */
let relogining = null;
function relogin() {
  if (relogining) return relogining;
  token = "";
  uni.removeStorageSync("token");
  relogining = ensureLogin(true).then(
    (v) => { relogining = null; return v; },
    (e) => { relogining = null; throw e; }
  );
  return relogining;
}

function request(method, path, data, _retried) {
  return new Promise((resolve, reject) => {
    uni.request({
      url: BASE_URL + path,
      method,
      data,
      header: { Authorization: "Bearer " + token },
      success: async (r) => {
        if (r.statusCode === 401 && !_retried) {
          try {
            await relogin();
            resolve(await request(method, path, data, true));
          } catch (e) {
            reject(e);
          }
          return;
        }
        r.statusCode < 400 ? resolve(r.data) : reject(new Error(r.data.detail || r.statusCode));
      },
      fail: (e) => reject(new Error(e.errMsg)),
    });
  });
}

export const api = {
  home: () => request("GET", "/api/home"),
  categories: () => request("GET", "/api/categories"),
  goodsList: (cat = "", kw = "", sort = "", offset = 0, limit = 10) =>
    request("GET", `/api/goods?cat=${encodeURIComponent(cat)}&kw=${encodeURIComponent(kw)}&sort=${sort}&offset=${offset}&limit=${limit}`),
  goodsDetail: (id) => request("GET", `/api/goods/${id}`),

  favorites: () => request("GET", "/api/favorites"),
  favAdd: (goods_id) => request("POST", "/api/favorites", { goods_id }),
  favDel: (goods_id) => request("DELETE", `/api/favorites/${goods_id}`),

  cart: () => request("GET", "/api/cart"),
  cartAdd: (goods_id, spec_id, qty = 1) => request("POST", "/api/cart", { goods_id, spec_id, qty }),
  cartQty: (item_id, qty) => request("PATCH", `/api/cart/${item_id}`, { qty }),
  cartDel: (item_id) => request("DELETE", `/api/cart/${item_id}`),

  addresses: () => request("GET", "/api/addresses"),
  addressGet: (id) => request("GET", `/api/addresses/${id}`),
  addressSave: (body, id) => request(id ? "PUT" : "POST", id ? `/api/addresses/${id}` : "/api/addresses", body),
  addressDel: (id) => request("DELETE", `/api/addresses/${id}`),

  coupons: () => request("GET", "/api/coupons"),
  myCoupons: () => request("GET", "/api/my_coupons"),
  takeCoupon: (coupon_id) => request("POST", "/api/coupons/take", { coupon_id }),

  orderPreview: (body) => request("POST", "/api/orders/preview", body),
  orderCreate: (body) => request("POST", "/api/orders", body),
  orders: (status = "") => request("GET", `/api/orders?status=${status}`),
  orderDetail: (id) => request("GET", `/api/orders/${id}`),
  orderPay: (id, user_coupon_id = "") => request("POST", `/api/orders/${id}/pay`, { user_coupon_id }),
  orderShip: (id) => request("POST", `/api/orders/${id}/ship`),
  orderReceive: (id) => request("POST", `/api/orders/${id}/receive`),
  orderCancel: (id) => request("POST", `/api/orders/${id}/cancel`),
  logistics: (id) => request("GET", `/api/orders/${id}/logistics`),

  reviews: (goods_id) => request("GET", `/api/goods/${goods_id}/reviews`),
  reviewAdd: (body) => request("POST", "/api/reviews", body),

  articles: () => request("GET", "/api/articles"),
  article: (id) => request("GET", `/api/articles/${id}`),
  profile: () => request("GET", "/api/profile"),
};

export async function ensureLogin() {
  if (token) return;
  const code = await new Promise((res) =>
    uni.login({ success: (r) => res(r.code), fail: () => res("") })
  );
  const j = await new Promise((resolve, reject) =>
    uni.request({
      url: BASE_URL + "/api/auth/login",
      method: "POST",
      header: { "Content-Type": "application/json" },
      data: { code },
      success: (r) => (r.statusCode < 400 ? resolve(r.data) : reject(new Error("登录失败"))),
      fail: (e) => reject(new Error(e.errMsg)),
    })
  );
  setToken(j.token);
}

export function fmtPrice(n) {
  return (Math.round(n * 100) / 100).toFixed(2).replace(/\.00$/, "");
}
