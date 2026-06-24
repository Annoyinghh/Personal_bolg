import { d as defineComponent, o as onMounted, k as createElementBlock, l as createVNode, m as unref, w as withCtx, aR as useRoute, g as computed, q as createTextVNode, F as Fragment, v as renderList, p as openBlock, x as createBlock, t as toDisplayString, y as createBaseVNode } from "./index-CvdWSD79.js";
import { u as useSourcesStore } from "./sources-CFYFg4d4.js";
import { N as NH2, B as Button, c as NTag } from "./useBridge-CyTTDBms.js";
import { N as NSpin, a as NDivider } from "./Spin-BhQtF7g6.js";
import { N as NGrid, a as NGi } from "./Grid-DSc9zgd0.js";
import { N as NCard } from "./Card--s_LnwGM.js";
import { N as NText } from "./text-DBe1Iq13.js";
const _hoisted_1 = { key: 0 };
const _hoisted_2 = { key: 1 };
const _hoisted_3 = { style: { "font-size": "13px", "line-height": "1.6", "white-space": "pre-wrap" } };
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "ContentCompare",
  setup(__props) {
    const route = useRoute();
    const store = useSourcesStore();
    const contents = computed(() => store.currentContents);
    const loading = computed(() => store.loading);
    const platformLabels = {
      xiaohongshu: "小红书",
      douyin: "抖音",
      wechat: "公众号",
      bilibili: "B站",
      weibo: "微博"
    };
    function platformLabel(p) {
      return platformLabels[p] || p;
    }
    function qaType(score) {
      if (score >= 85) return "success";
      if (score >= 70) return "warning";
      return "error";
    }
    function parseJSON(str) {
      try {
        return JSON.parse(str);
      } catch {
        return [];
      }
    }
    onMounted(() => {
      const id = route.params.id;
      store.fetchSourceById(id);
    });
    return (_ctx, _cache) => {
      return loading.value ? (openBlock(), createElementBlock("div", _hoisted_1, [
        createVNode(unref(NSpin), { size: "large" })
      ])) : (openBlock(), createElementBlock("div", _hoisted_2, [
        createVNode(unref(NH2), null, {
          default: withCtx(() => [
            _cache[2] || (_cache[2] = createTextVNode(" 内容对比 ", -1)),
            createVNode(unref(Button), {
              quaternary: "",
              size: "small",
              onClick: _cache[0] || (_cache[0] = ($event) => _ctx.$router.back()),
              style: { "margin-left": "8px" }
            }, {
              default: withCtx(() => [..._cache[1] || (_cache[1] = [
                createTextVNode("返回", -1)
              ])]),
              _: 1
            })
          ]),
          _: 1
        }),
        createVNode(unref(NGrid), {
          cols: contents.value.length,
          "x-gap": 16,
          responsive: "screen"
        }, {
          default: withCtx(() => [
            (openBlock(true), createElementBlock(Fragment, null, renderList(contents.value, (content) => {
              return openBlock(), createBlock(unref(NGi), {
                key: content.id
              }, {
                default: withCtx(() => [
                  createVNode(unref(NCard), {
                    title: platformLabel(content.platform),
                    size: "small"
                  }, {
                    "header-extra": withCtx(() => [
                      createVNode(unref(NTag), {
                        type: qaType(content.qa_score),
                        size: "small"
                      }, {
                        default: withCtx(() => [
                          createTextVNode(toDisplayString(content.qa_score) + "分 ", 1)
                        ]),
                        _: 2
                      }, 1032, ["type"])
                    ]),
                    default: withCtx(() => [
                      createVNode(unref(NText), { strong: "" }, {
                        default: withCtx(() => [
                          createTextVNode(toDisplayString(content.title), 1)
                        ]),
                        _: 2
                      }, 1024),
                      createVNode(unref(NDivider), { style: { "margin": "8px 0" } }),
                      createBaseVNode("div", _hoisted_3, toDisplayString(content.body), 1),
                      createVNode(unref(NDivider), { style: { "margin": "8px 0" } }),
                      createVNode(unref(NText), {
                        depth: "3",
                        style: { "font-size": "12px" }
                      }, {
                        default: withCtx(() => [..._cache[3] || (_cache[3] = [
                          createTextVNode("备选标题：", -1)
                        ])]),
                        _: 1
                      }),
                      (openBlock(true), createElementBlock(Fragment, null, renderList(parseJSON(content.title_candidates), (t, i) => {
                        return openBlock(), createElementBlock("div", {
                          key: i,
                          style: { "font-size": "12px", "color": "#999" }
                        }, toDisplayString(i + 1) + ". " + toDisplayString(t), 1);
                      }), 128))
                    ]),
                    _: 2
                  }, 1032, ["title"])
                ]),
                _: 2
              }, 1024);
            }), 128))
          ]),
          _: 1
        }, 8, ["cols"])
      ]));
    };
  }
});
export {
  _sfc_main as default
};
