import { N as NH2, a as api, c as NTag, B as Button } from "./useBridge-CyTTDBms.js";
import { d as defineComponent, o as onMounted, k as createElementBlock, l as createVNode, w as withCtx, m as unref, j as ref, q as createTextVNode, t as toDisplayString, p as openBlock } from "./index-CvdWSD79.js";
import { N as NCard } from "./Card--s_LnwGM.js";
import { N as NSpace } from "./Space-CPFzd4JT.js";
import { N as NText } from "./text-DBe1Iq13.js";
import { a as NDescriptions, N as NDescriptionsItem } from "./DescriptionsItem-BViqq8RU.js";
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "Settings",
  setup(__props) {
    const bridgeUrl = window.contentForge?.bridgeUrl || "http://127.0.0.1:21570";
    const connected = ref(false);
    async function checkConnection() {
      try {
        const res = await api.get("/api/health");
        connected.value = res.status === 200;
      } catch {
        connected.value = false;
      }
    }
    onMounted(() => checkConnection());
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", null, [
        createVNode(unref(NH2), null, {
          default: withCtx(() => [..._cache[0] || (_cache[0] = [
            createTextVNode("设置", -1)
          ])]),
          _: 1
        }),
        createVNode(unref(NCard), {
          title: "连接状态",
          style: { "margin-bottom": "16px" }
        }, {
          default: withCtx(() => [
            createVNode(unref(NSpace), { align: "center" }, {
              default: withCtx(() => [
                createVNode(unref(NTag), {
                  type: connected.value ? "success" : "error"
                }, {
                  default: withCtx(() => [
                    createTextVNode(toDisplayString(connected.value ? "已连接" : "未连接"), 1)
                  ]),
                  _: 1
                }, 8, ["type"]),
                createVNode(unref(NText), { depth: "3" }, {
                  default: withCtx(() => [
                    createTextVNode(toDisplayString(unref(bridgeUrl)), 1)
                  ]),
                  _: 1
                }),
                createVNode(unref(Button), {
                  size: "small",
                  onClick: checkConnection
                }, {
                  default: withCtx(() => [..._cache[1] || (_cache[1] = [
                    createTextVNode("检测连接", -1)
                  ])]),
                  _: 1
                })
              ]),
              _: 1
            })
          ]),
          _: 1
        }),
        createVNode(unref(NCard), { title: "关于" }, {
          default: withCtx(() => [
            createVNode(unref(NDescriptions), {
              column: 1,
              "label-placement": "left"
            }, {
              default: withCtx(() => [
                createVNode(unref(NDescriptionsItem), { label: "版本" }, {
                  default: withCtx(() => [..._cache[2] || (_cache[2] = [
                    createTextVNode("0.1.0", -1)
                  ])]),
                  _: 1
                }),
                createVNode(unref(NDescriptionsItem), { label: "技术栈" }, {
                  default: withCtx(() => [..._cache[3] || (_cache[3] = [
                    createTextVNode("Electron + Vue 3 + FastAPI + Python", -1)
                  ])]),
                  _: 1
                }),
                createVNode(unref(NDescriptionsItem), { label: "Python后端" }, {
                  default: withCtx(() => [..._cache[4] || (_cache[4] = [
                    createTextVNode("contentforge (pip install -e .)", -1)
                  ])]),
                  _: 1
                })
              ]),
              _: 1
            })
          ]),
          _: 1
        })
      ]);
    };
  }
});
export {
  _sfc_main as default
};
