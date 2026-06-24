import { i as defineStore, j as ref } from "./index-CvdWSD79.js";
import { a as api } from "./useBridge-CyTTDBms.js";
const useSourcesStore = defineStore("sources", () => {
  const sources = ref([]);
  const currentSource = ref(null);
  const currentContents = ref([]);
  const currentExtraction = ref(null);
  const loading = ref(false);
  async function fetchSources() {
    loading.value = true;
    try {
      const res = await api.get("/api/sources");
      sources.value = res.data;
    } finally {
      loading.value = false;
    }
  }
  async function fetchSourceById(id) {
    loading.value = true;
    try {
      const [sourceRes, contentsRes, extractionRes] = await Promise.all([
        api.get(`/api/sources/${id}`),
        api.get(`/api/sources/${id}/contents`),
        api.get(`/api/sources/${id}/extraction`)
      ]);
      currentSource.value = sourceRes.data;
      currentContents.value = contentsRes.data;
      currentExtraction.value = extractionRes.data;
    } finally {
      loading.value = false;
    }
  }
  async function deleteSource(id) {
    await api.delete(`/api/sources/${id}`);
    sources.value = sources.value.filter((s) => s.id !== id);
  }
  async function searchSources(query) {
    const res = await api.get("/api/search", { params: { q: query } });
    sources.value = res.data;
  }
  return {
    sources,
    currentSource,
    currentContents,
    currentExtraction,
    loading,
    fetchSources,
    fetchSourceById,
    deleteSource,
    searchSources
  };
});
export {
  useSourcesStore as u
};
