import { c as cB, a as cE, d as defineComponent, h, r as resolveWrappedSlot, u as useConfig, b as useTheme, s as statisticLight, e as useRtl, f as useThemeClass, g as computed, i as defineStore, j as ref, o as onMounted, k as createElementBlock, l as createVNode, w as withCtx, m as unref, n as useRouter, p as openBlock, q as createTextVNode, t as toDisplayString, F as Fragment, v as renderList, x as createBlock, y as createBaseVNode } from "./index-CvdWSD79.js";
import { a as api, N as NH2, b as NH3, B as Button } from "./useBridge-CyTTDBms.js";
import { u as useSourcesStore } from "./sources-CFYFg4d4.js";
import { N as NGrid, a as NGi } from "./Grid-DSc9zgd0.js";
import { N as NDataTable } from "./DataTable-0I1u15Zs.js";
import { N as NCard } from "./Card--s_LnwGM.js";
import "./Checkbox-C5Axlr_k.js";
import "./Input-CvLwKGQQ.js";
import "./Eye-BjchJPA1.js";
import "./Select-ButOiNVQ.js";
import "./download-DwbQunhL.js";
const style = cB("statistic", [cE("label", `
 font-weight: var(--n-label-font-weight);
 transition: .3s color var(--n-bezier);
 font-size: var(--n-label-font-size);
 color: var(--n-label-text-color);
 `), cB("statistic-value", `
 margin-top: 4px;
 font-weight: var(--n-value-font-weight);
 `, [cE("prefix", `
 margin: 0 4px 0 0;
 font-size: var(--n-value-font-size);
 transition: .3s color var(--n-bezier);
 color: var(--n-value-prefix-text-color);
 `, [cB("icon", {
  verticalAlign: "-0.125em"
})]), cE("content", `
 font-size: var(--n-value-font-size);
 transition: .3s color var(--n-bezier);
 color: var(--n-value-text-color);
 `), cE("suffix", `
 margin: 0 0 0 4px;
 font-size: var(--n-value-font-size);
 transition: .3s color var(--n-bezier);
 color: var(--n-value-suffix-text-color);
 `, [cB("icon", {
  verticalAlign: "-0.125em"
})])])]);
const statisticProps = Object.assign(Object.assign({}, useTheme.props), {
  tabularNums: Boolean,
  label: String,
  value: [String, Number]
});
const NStatistic = defineComponent({
  name: "Statistic",
  props: statisticProps,
  slots: Object,
  setup(props) {
    const {
      mergedClsPrefixRef,
      inlineThemeDisabled,
      mergedRtlRef
    } = useConfig(props);
    const themeRef = useTheme("Statistic", "-statistic", style, statisticLight, props, mergedClsPrefixRef);
    const rtlEnabledRef = useRtl("Statistic", mergedRtlRef, mergedClsPrefixRef);
    const cssVarsRef = computed(() => {
      const {
        self: {
          labelFontWeight,
          valueFontSize,
          valueFontWeight,
          valuePrefixTextColor,
          labelTextColor,
          valueSuffixTextColor,
          valueTextColor,
          labelFontSize
        },
        common: {
          cubicBezierEaseInOut
        }
      } = themeRef.value;
      return {
        "--n-bezier": cubicBezierEaseInOut,
        "--n-label-font-size": labelFontSize,
        "--n-label-font-weight": labelFontWeight,
        "--n-label-text-color": labelTextColor,
        "--n-value-font-weight": valueFontWeight,
        "--n-value-font-size": valueFontSize,
        "--n-value-prefix-text-color": valuePrefixTextColor,
        "--n-value-suffix-text-color": valueSuffixTextColor,
        "--n-value-text-color": valueTextColor
      };
    });
    const themeClassHandle = inlineThemeDisabled ? useThemeClass("statistic", void 0, cssVarsRef, props) : void 0;
    return {
      rtlEnabled: rtlEnabledRef,
      mergedClsPrefix: mergedClsPrefixRef,
      cssVars: inlineThemeDisabled ? void 0 : cssVarsRef,
      themeClass: themeClassHandle === null || themeClassHandle === void 0 ? void 0 : themeClassHandle.themeClass,
      onRender: themeClassHandle === null || themeClassHandle === void 0 ? void 0 : themeClassHandle.onRender
    };
  },
  render() {
    var _a;
    const {
      mergedClsPrefix,
      $slots: {
        default: defaultSlot,
        label: labelSlot,
        prefix: prefixSlot,
        suffix: suffixSlot
      }
    } = this;
    (_a = this.onRender) === null || _a === void 0 ? void 0 : _a.call(this);
    return h("div", {
      class: [`${mergedClsPrefix}-statistic`, this.themeClass, this.rtlEnabled && `${mergedClsPrefix}-statistic--rtl`],
      style: this.cssVars
    }, resolveWrappedSlot(labelSlot, (children) => h("div", {
      class: `${mergedClsPrefix}-statistic__label`
    }, this.label || children)), h("div", {
      class: `${mergedClsPrefix}-statistic-value`,
      style: {
        fontVariantNumeric: this.tabularNums ? "tabular-nums" : ""
      }
    }, resolveWrappedSlot(prefixSlot, (children) => children && h("span", {
      class: `${mergedClsPrefix}-statistic-value__prefix`
    }, children)), this.value !== void 0 ? h("span", {
      class: `${mergedClsPrefix}-statistic-value__content`
    }, this.value) : resolveWrappedSlot(defaultSlot, (children) => children && h("span", {
      class: `${mergedClsPrefix}-statistic-value__content`
    }, children)), resolveWrappedSlot(suffixSlot, (children) => children && h("span", {
      class: `${mergedClsPrefix}-statistic-value__suffix`
    }, children))));
  }
});
const useStatsStore = defineStore("stats", () => {
  const stats = ref({ total_sources: 0, total_contents: 0, by_platform: {} });
  const loading = ref(false);
  async function fetchStats() {
    loading.value = true;
    try {
      const res = await api.get("/api/stats");
      stats.value = res.data;
    } finally {
      loading.value = false;
    }
  }
  return { stats, loading, fetchStats };
});
const _hoisted_1 = { style: { "text-align": "center" } };
const _hoisted_2 = { style: { "font-size": "12px", "color": "#999" } };
const _hoisted_3 = { style: { "font-size": "24px", "font-weight": "700", "color": "#63e2b7" } };
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "Dashboard",
  setup(__props) {
    const router = useRouter();
    const statsStore = useStatsStore();
    const sourcesStore = useSourcesStore();
    const stats = computed(() => statsStore.stats);
    const sources = computed(() => sourcesStore.sources.slice(0, 10));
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
    const sourceColumns = [
      { title: "标题", key: "title", ellipsis: { tooltip: true } },
      { title: "类型", key: "type", width: 80 },
      { title: "状态", key: "status", width: 80 },
      {
        title: "操作",
        key: "actions",
        width: 120,
        render(row) {
          return h(Button, {
            size: "small",
            quaternary: true,
            onClick: () => router.push(`/sources/${row.id}`)
          }, { default: () => "查看" });
        }
      }
    ];
    onMounted(async () => {
      await Promise.all([statsStore.fetchStats(), sourcesStore.fetchSources()]);
    });
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", null, [
        createVNode(unref(NH2), null, {
          default: withCtx(() => [..._cache[1] || (_cache[1] = [
            createTextVNode("仪表盘", -1)
          ])]),
          _: 1
        }),
        createVNode(unref(NGrid), {
          cols: 4,
          "x-gap": 16,
          "y-gap": 16
        }, {
          default: withCtx(() => [
            createVNode(unref(NGi), null, {
              default: withCtx(() => [
                createVNode(unref(NCard), null, {
                  default: withCtx(() => [
                    createVNode(unref(NStatistic), {
                      label: "素材总数",
                      value: stats.value.total_sources
                    }, null, 8, ["value"])
                  ]),
                  _: 1
                })
              ]),
              _: 1
            }),
            createVNode(unref(NGi), null, {
              default: withCtx(() => [
                createVNode(unref(NCard), null, {
                  default: withCtx(() => [
                    createVNode(unref(NStatistic), {
                      label: "内容总数",
                      value: stats.value.total_contents
                    }, null, 8, ["value"])
                  ]),
                  _: 1
                })
              ]),
              _: 1
            }),
            createVNode(unref(NGi), null, {
              default: withCtx(() => [
                createVNode(unref(NCard), null, {
                  default: withCtx(() => [
                    createVNode(unref(NStatistic), { label: "平台覆盖" }, {
                      default: withCtx(() => [
                        createTextVNode(toDisplayString(Object.keys(stats.value.by_platform).length) + " / 5 ", 1)
                      ]),
                      _: 1
                    })
                  ]),
                  _: 1
                })
              ]),
              _: 1
            }),
            createVNode(unref(NGi), null, {
              default: withCtx(() => [
                createVNode(unref(NCard), null, {
                  default: withCtx(() => [
                    createVNode(unref(Button), {
                      type: "primary",
                      size: "large",
                      block: "",
                      onClick: _cache[0] || (_cache[0] = ($event) => _ctx.$router.push("/generate"))
                    }, {
                      default: withCtx(() => [..._cache[2] || (_cache[2] = [
                        createTextVNode(" 开始创作 ", -1)
                      ])]),
                      _: 1
                    })
                  ]),
                  _: 1
                })
              ]),
              _: 1
            })
          ]),
          _: 1
        }),
        createVNode(unref(NH3), { style: { "margin-top": "24px" } }, {
          default: withCtx(() => [..._cache[3] || (_cache[3] = [
            createTextVNode("各平台内容数", -1)
          ])]),
          _: 1
        }),
        createVNode(unref(NGrid), {
          cols: 5,
          "x-gap": 12
        }, {
          default: withCtx(() => [
            (openBlock(true), createElementBlock(Fragment, null, renderList(stats.value.by_platform, (count, platform) => {
              return openBlock(), createBlock(unref(NGi), { key: platform }, {
                default: withCtx(() => [
                  createVNode(unref(NCard), { size: "small" }, {
                    default: withCtx(() => [
                      createBaseVNode("div", _hoisted_1, [
                        createBaseVNode("div", _hoisted_2, toDisplayString(platformLabel(platform)), 1),
                        createBaseVNode("div", _hoisted_3, toDisplayString(count), 1)
                      ])
                    ]),
                    _: 2
                  }, 1024)
                ]),
                _: 2
              }, 1024);
            }), 128))
          ]),
          _: 1
        }),
        createVNode(unref(NH3), { style: { "margin-top": "24px" } }, {
          default: withCtx(() => [..._cache[4] || (_cache[4] = [
            createTextVNode("最近素材", -1)
          ])]),
          _: 1
        }),
        createVNode(unref(NDataTable), {
          columns: sourceColumns,
          data: sources.value,
          bordered: false,
          size: "small"
        }, null, 8, ["data"])
      ]);
    };
  }
});
export {
  _sfc_main as default
};
