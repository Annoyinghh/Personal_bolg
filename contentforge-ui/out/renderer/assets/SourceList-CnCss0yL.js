import { z as createInjectionKey, d as defineComponent, A as resolveSlot, h, r as resolveWrappedSlot, N as NBaseIcon, W as WarningIcon, u as useConfig, B as inject, f as useThemeClass, C as toRef, g as computed, D as keysOf, c as cB, a as cE, E as c, G as NPopover, H as omit, I as keep, b as useTheme, J as popconfirmLight, j as ref, K as call, L as popoverBaseProps, M as provide, o as onMounted, k as createElementBlock, l as createVNode, w as withCtx, m as unref, q as createTextVNode, n as useRouter, p as openBlock } from "./index-CvdWSD79.js";
import { u as useSourcesStore } from "./sources-CFYFg4d4.js";
import { u as useMessage } from "./use-message-D08B5Jx5.js";
import { N as NSpace } from "./Space-CPFzd4JT.js";
import { N as NInput } from "./Input-CvLwKGQQ.js";
import { B as Button, N as NH2 } from "./useBridge-CyTTDBms.js";
import { u as useLocale } from "./Eye-BjchJPA1.js";
import { N as NDataTable } from "./DataTable-0I1u15Zs.js";
import "./Checkbox-C5Axlr_k.js";
import "./Select-ButOiNVQ.js";
import "./download-DwbQunhL.js";
const popconfirmInjectionKey = createInjectionKey("n-popconfirm");
const panelProps = {
  positiveText: String,
  negativeText: String,
  showIcon: {
    type: Boolean,
    default: true
  },
  onPositiveClick: {
    type: Function,
    required: true
  },
  onNegativeClick: {
    type: Function,
    required: true
  }
};
const panelPropKeys = keysOf(panelProps);
const PopconfirmPanel = defineComponent({
  name: "NPopconfirmPanel",
  props: panelProps,
  setup(props) {
    const {
      localeRef
    } = useLocale("Popconfirm");
    const {
      inlineThemeDisabled
    } = useConfig();
    const {
      mergedClsPrefixRef,
      mergedThemeRef,
      props: popconfirmProps2
    } = inject(popconfirmInjectionKey);
    const cssVarsRef = computed(() => {
      const {
        common: {
          cubicBezierEaseInOut
        },
        self: {
          fontSize,
          iconSize,
          iconColor
        }
      } = mergedThemeRef.value;
      return {
        "--n-bezier": cubicBezierEaseInOut,
        "--n-font-size": fontSize,
        "--n-icon-size": iconSize,
        "--n-icon-color": iconColor
      };
    });
    const themeClassHandle = inlineThemeDisabled ? useThemeClass("popconfirm-panel", void 0, cssVarsRef, popconfirmProps2) : void 0;
    return Object.assign(Object.assign({}, useLocale("Popconfirm")), {
      mergedClsPrefix: mergedClsPrefixRef,
      cssVars: inlineThemeDisabled ? void 0 : cssVarsRef,
      localizedPositiveText: computed(() => {
        return props.positiveText || localeRef.value.positiveText;
      }),
      localizedNegativeText: computed(() => {
        return props.negativeText || localeRef.value.negativeText;
      }),
      positiveButtonProps: toRef(popconfirmProps2, "positiveButtonProps"),
      negativeButtonProps: toRef(popconfirmProps2, "negativeButtonProps"),
      handlePositiveClick(e) {
        props.onPositiveClick(e);
      },
      handleNegativeClick(e) {
        props.onNegativeClick(e);
      },
      themeClass: themeClassHandle === null || themeClassHandle === void 0 ? void 0 : themeClassHandle.themeClass,
      onRender: themeClassHandle === null || themeClassHandle === void 0 ? void 0 : themeClassHandle.onRender
    });
  },
  render() {
    var _a;
    const {
      mergedClsPrefix,
      showIcon,
      $slots
    } = this;
    const actionContentNode = resolveSlot($slots.action, () => this.negativeText === null && this.positiveText === null ? [] : [this.negativeText !== null && h(Button, Object.assign({
      size: "small",
      onClick: this.handleNegativeClick
    }, this.negativeButtonProps), {
      default: () => this.localizedNegativeText
    }), this.positiveText !== null && h(Button, Object.assign({
      size: "small",
      type: "primary",
      onClick: this.handlePositiveClick
    }, this.positiveButtonProps), {
      default: () => this.localizedPositiveText
    })]);
    (_a = this.onRender) === null || _a === void 0 ? void 0 : _a.call(this);
    return h("div", {
      class: [`${mergedClsPrefix}-popconfirm__panel`, this.themeClass],
      style: this.cssVars
    }, resolveWrappedSlot($slots.default, (children) => showIcon || children ? h("div", {
      class: `${mergedClsPrefix}-popconfirm__body`
    }, showIcon ? h("div", {
      class: `${mergedClsPrefix}-popconfirm__icon`
    }, resolveSlot($slots.icon, () => [h(NBaseIcon, {
      clsPrefix: mergedClsPrefix
    }, {
      default: () => h(WarningIcon, null)
    })])) : null, children) : null), actionContentNode ? h("div", {
      class: [`${mergedClsPrefix}-popconfirm__action`]
    }, actionContentNode) : null);
  }
});
const style = cB("popconfirm", [cE("body", `
 font-size: var(--n-font-size);
 display: flex;
 align-items: center;
 flex-wrap: nowrap;
 position: relative;
 `, [cE("icon", `
 display: flex;
 font-size: var(--n-icon-size);
 color: var(--n-icon-color);
 transition: color .3s var(--n-bezier);
 margin: 0 8px 0 0;
 `)]), cE("action", `
 display: flex;
 justify-content: flex-end;
 `, [c("&:not(:first-child)", "margin-top: 8px"), cB("button", [c("&:not(:last-child)", "margin-right: 8px;")])])]);
const popconfirmProps = Object.assign(Object.assign(Object.assign({}, useTheme.props), popoverBaseProps), {
  positiveText: String,
  negativeText: String,
  showIcon: {
    type: Boolean,
    default: true
  },
  trigger: {
    type: String,
    default: "click"
  },
  positiveButtonProps: Object,
  negativeButtonProps: Object,
  onPositiveClick: Function,
  onNegativeClick: Function
});
const NPopconfirm = defineComponent({
  name: "Popconfirm",
  props: popconfirmProps,
  slots: Object,
  __popover__: true,
  setup(props) {
    const {
      mergedClsPrefixRef
    } = useConfig();
    const themeRef = useTheme("Popconfirm", "-popconfirm", style, popconfirmLight, props, mergedClsPrefixRef);
    const popoverInstRef = ref(null);
    function handlePositiveClick(e) {
      var _a;
      if (!((_a = popoverInstRef.value) === null || _a === void 0 ? void 0 : _a.getMergedShow())) return;
      const {
        onPositiveClick,
        "onUpdate:show": onUpdateShow
      } = props;
      void Promise.resolve(onPositiveClick ? onPositiveClick(e) : true).then((value) => {
        var _a2;
        if (value === false) return;
        (_a2 = popoverInstRef.value) === null || _a2 === void 0 ? void 0 : _a2.setShow(false);
        if (onUpdateShow) call(onUpdateShow, false);
      });
    }
    function handleNegativeClick(e) {
      var _a;
      if (!((_a = popoverInstRef.value) === null || _a === void 0 ? void 0 : _a.getMergedShow())) return;
      const {
        onNegativeClick,
        "onUpdate:show": onUpdateShow
      } = props;
      void Promise.resolve(onNegativeClick ? onNegativeClick(e) : true).then((value) => {
        var _a2;
        if (value === false) return;
        (_a2 = popoverInstRef.value) === null || _a2 === void 0 ? void 0 : _a2.setShow(false);
        if (onUpdateShow) call(onUpdateShow, false);
      });
    }
    provide(popconfirmInjectionKey, {
      mergedThemeRef: themeRef,
      mergedClsPrefixRef,
      props
    });
    const returned = {
      setShow(value) {
        var _a;
        (_a = popoverInstRef.value) === null || _a === void 0 ? void 0 : _a.setShow(value);
      },
      syncPosition() {
        var _a;
        (_a = popoverInstRef.value) === null || _a === void 0 ? void 0 : _a.syncPosition();
      },
      mergedTheme: themeRef,
      popoverInstRef,
      handlePositiveClick,
      handleNegativeClick
    };
    return returned;
  },
  render() {
    const {
      $slots: slots,
      $props: props,
      mergedTheme
    } = this;
    return h(NPopover, Object.assign({}, omit(props, panelPropKeys), {
      theme: mergedTheme.peers.Popover,
      themeOverrides: mergedTheme.peerOverrides.Popover,
      internalExtraClass: ["popconfirm"],
      ref: "popoverInstRef"
    }), {
      trigger: slots.trigger,
      default: () => {
        const panelProps2 = keep(props, panelPropKeys);
        return h(PopconfirmPanel, Object.assign({}, panelProps2, {
          onPositiveClick: this.handlePositiveClick,
          onNegativeClick: this.handleNegativeClick
        }), slots);
      }
    });
  }
});
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "SourceList",
  setup(__props) {
    const router = useRouter();
    const message = useMessage();
    const store = useSourcesStore();
    const sources = computed(() => store.sources);
    const loading = computed(() => store.loading);
    const searchQuery = ref("");
    let searchTimer = null;
    function handleSearch(value) {
      clearTimeout(searchTimer);
      searchTimer = setTimeout(() => {
        if (value.trim()) {
          store.searchSources(value.trim());
        } else {
          store.fetchSources();
        }
      }, 300);
    }
    const columns = [
      { title: "标题", key: "title", ellipsis: { tooltip: true } },
      { title: "类型", key: "type", width: 80 },
      { title: "状态", key: "status", width: 100 },
      {
        title: "操作",
        key: "actions",
        width: 160,
        render(row) {
          return h(NSpace, null, {
            default: () => [
              h(Button, {
                size: "small",
                quaternary: true,
                onClick: () => router.push(`/sources/${row.id}`)
              }, { default: () => "查看" }),
              h(Button, {
                size: "small",
                quaternary: true,
                onClick: () => router.push(`/compare/${row.id}`)
              }, { default: () => "对比" }),
              h(NPopconfirm, {
                onPositiveClick: async () => {
                  await store.deleteSource(row.id);
                  message.success("已删除");
                }
              }, {
                trigger: () => h(Button, { size: "small", quaternary: true, type: "error" }, { default: () => "删除" }),
                default: () => "确定删除此素材？"
              })
            ]
          });
        }
      }
    ];
    onMounted(() => store.fetchSources());
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", null, [
        createVNode(unref(NH2), null, {
          default: withCtx(() => [..._cache[2] || (_cache[2] = [
            createTextVNode("素材库", -1)
          ])]),
          _: 1
        }),
        createVNode(unref(NSpace), {
          justify: "space-between",
          style: { "margin-bottom": "16px" }
        }, {
          default: withCtx(() => [
            createVNode(unref(NInput), {
              value: searchQuery.value,
              "onUpdate:value": [
                _cache[0] || (_cache[0] = ($event) => searchQuery.value = $event),
                handleSearch
              ],
              placeholder: "搜索素材...",
              clearable: "",
              style: { "width": "300px" }
            }, null, 8, ["value"]),
            createVNode(unref(Button), {
              type: "primary",
              onClick: _cache[1] || (_cache[1] = ($event) => _ctx.$router.push("/generate"))
            }, {
              default: withCtx(() => [..._cache[3] || (_cache[3] = [
                createTextVNode("新建内容", -1)
              ])]),
              _: 1
            })
          ]),
          _: 1
        }),
        createVNode(unref(NDataTable), {
          columns,
          data: sources.value,
          loading: loading.value,
          bordered: false
        }, null, 8, ["data", "loading"])
      ]);
    };
  }
});
export {
  _sfc_main as default
};
