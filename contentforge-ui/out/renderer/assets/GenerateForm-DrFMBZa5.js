import { d as defineComponent, k as createElementBlock, l as createVNode, w as withCtx, m as unref, j as ref, q as createTextVNode, t as toDisplayString, g as computed, n as useRouter, p as openBlock } from "./index-CvdWSD79.js";
import { u as useGenerationStore } from "./generation-DNi81eQb.js";
import { N as NForm, a as NFormItem } from "./FormItem-DQXj0xab.js";
import { a as NCheckboxGroup, N as NCheckbox } from "./Checkbox-C5Axlr_k.js";
import { a as NSelect } from "./Select-ButOiNVQ.js";
import { N as NH2, B as Button } from "./useBridge-CyTTDBms.js";
import { u as useMessage } from "./use-message-D08B5Jx5.js";
import { N as NInput } from "./Input-CvLwKGQQ.js";
import { N as NSpace } from "./Space-CPFzd4JT.js";
import "./Eye-BjchJPA1.js";
const _sfc_main = /* @__PURE__ */ defineComponent({
  __name: "GenerateForm",
  setup(__props) {
    const router = useRouter();
    const message = useMessage();
    const genStore = useGenerationStore();
    const form = ref({
      title: "",
      text: "",
      platforms: ["xiaohongshu", "wechat"],
      framework: "5W2H"
    });
    const frameworkOptions = [
      { label: "5W2H（事件/新闻）", value: "5W2H" },
      { label: "SWOT（竞争分析）", value: "SWOT" },
      { label: "STAR（案例/故事）", value: "STAR" },
      { label: "PDCA（流程改进）", value: "PDCA" },
      { label: "3C（商业分析）", value: "3C" },
      { label: "PEST（宏观环境）", value: "PEST" },
      { label: "自动检测", value: "auto" }
    ];
    const generating = computed(() => genStore.loading);
    const canSubmit = computed(
      () => form.value.title.trim() && form.value.text.trim() && form.value.platforms.length > 0
    );
    async function handleGenerate() {
      try {
        const result = await genStore.generate({
          title: form.value.title,
          text: form.value.text,
          platforms: form.value.platforms,
          framework: form.value.framework
        });
        message.success("内容生成成功！");
        router.push(`/compare/${result.source.id}`);
      } catch {
        message.error(genStore.error || "生成失败");
      }
    }
    return (_ctx, _cache) => {
      return openBlock(), createElementBlock("div", null, [
        createVNode(unref(NH2), null, {
          default: withCtx(() => [..._cache[4] || (_cache[4] = [
            createTextVNode("生成内容", -1)
          ])]),
          _: 1
        }),
        createVNode(unref(NForm), {
          ref: "formRef",
          model: form.value,
          "label-placement": "left",
          "label-width": "80"
        }, {
          default: withCtx(() => [
            createVNode(unref(NFormItem), { label: "标题" }, {
              default: withCtx(() => [
                createVNode(unref(NInput), {
                  value: form.value.title,
                  "onUpdate:value": _cache[0] || (_cache[0] = ($event) => form.value.title = $event),
                  placeholder: "输入素材标题"
                }, null, 8, ["value"])
              ]),
              _: 1
            }),
            createVNode(unref(NFormItem), { label: "正文" }, {
              default: withCtx(() => [
                createVNode(unref(NInput), {
                  value: form.value.text,
                  "onUpdate:value": _cache[1] || (_cache[1] = ($event) => form.value.text = $event),
                  type: "textarea",
                  placeholder: "粘贴或输入原始素材文本...",
                  autosize: { minRows: 6, maxRows: 20 }
                }, null, 8, ["value"])
              ]),
              _: 1
            }),
            createVNode(unref(NFormItem), { label: "平台" }, {
              default: withCtx(() => [
                createVNode(unref(NCheckboxGroup), {
                  value: form.value.platforms,
                  "onUpdate:value": _cache[2] || (_cache[2] = ($event) => form.value.platforms = $event)
                }, {
                  default: withCtx(() => [
                    createVNode(unref(NSpace), null, {
                      default: withCtx(() => [
                        createVNode(unref(NCheckbox), { value: "xiaohongshu" }, {
                          default: withCtx(() => [..._cache[5] || (_cache[5] = [
                            createTextVNode("小红书", -1)
                          ])]),
                          _: 1
                        }),
                        createVNode(unref(NCheckbox), { value: "douyin" }, {
                          default: withCtx(() => [..._cache[6] || (_cache[6] = [
                            createTextVNode("抖音", -1)
                          ])]),
                          _: 1
                        }),
                        createVNode(unref(NCheckbox), { value: "wechat" }, {
                          default: withCtx(() => [..._cache[7] || (_cache[7] = [
                            createTextVNode("公众号", -1)
                          ])]),
                          _: 1
                        }),
                        createVNode(unref(NCheckbox), { value: "bilibili" }, {
                          default: withCtx(() => [..._cache[8] || (_cache[8] = [
                            createTextVNode("B站", -1)
                          ])]),
                          _: 1
                        }),
                        createVNode(unref(NCheckbox), { value: "weibo" }, {
                          default: withCtx(() => [..._cache[9] || (_cache[9] = [
                            createTextVNode("微博", -1)
                          ])]),
                          _: 1
                        })
                      ]),
                      _: 1
                    })
                  ]),
                  _: 1
                }, 8, ["value"])
              ]),
              _: 1
            }),
            createVNode(unref(NFormItem), { label: "框架" }, {
              default: withCtx(() => [
                createVNode(unref(NSelect), {
                  value: form.value.framework,
                  "onUpdate:value": _cache[3] || (_cache[3] = ($event) => form.value.framework = $event),
                  options: frameworkOptions,
                  style: { "width": "200px" }
                }, null, 8, ["value"])
              ]),
              _: 1
            }),
            createVNode(unref(NFormItem), null, {
              default: withCtx(() => [
                createVNode(unref(Button), {
                  type: "primary",
                  loading: generating.value,
                  disabled: !canSubmit.value,
                  onClick: handleGenerate
                }, {
                  default: withCtx(() => [
                    createTextVNode(toDisplayString(generating.value ? "生成中..." : "生成内容"), 1)
                  ]),
                  _: 1
                }, 8, ["loading", "disabled"])
              ]),
              _: 1
            })
          ]),
          _: 1
        }, 8, ["model"])
      ]);
    };
  }
});
export {
  _sfc_main as default
};
