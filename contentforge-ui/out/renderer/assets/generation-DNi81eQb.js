import { i as defineStore, j as ref } from "./index-CvdWSD79.js";
import { a as api } from "./useBridge-CyTTDBms.js";
const useGenerationStore = defineStore("generation", () => {
  const loading = ref(false);
  const result = ref(null);
  const error = ref(null);
  async function generate(params) {
    loading.value = true;
    error.value = null;
    try {
      const res = await api.post("/api/generate", params);
      result.value = res.data;
      return result.value;
    } catch (err) {
      error.value = err.response?.data?.detail || err.message;
      throw err;
    } finally {
      loading.value = false;
    }
  }
  async function exportWechat(contentId, outputPath) {
    await api.post("/api/export/wechat", { content_id: contentId, output_path: outputPath });
  }
  async function exportDouyin(contentId, outputPath) {
    await api.post("/api/export/douyin", { content_id: contentId, output_path: outputPath });
  }
  return { loading, result, error, generate, exportWechat, exportDouyin };
});
export {
  useGenerationStore as u
};
