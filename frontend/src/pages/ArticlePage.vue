<template>
  <q-page padding>
    <q-btn
      flat
      dense
      icon="arrow_back"
      label="Назад"
      to="/knowledge"
      class="q-mb-sm"
    />

    <template v-if="a">
      <div class="text-h5">{{ a.title }}</div>
      <div class="text-caption text-grey q-mb-sm">
        Обновлено {{ new Date(a.updated_at).toLocaleDateString("ru-RU") }}
      </div>

      <div class="q-mb-md">
        <q-badge
          v-for="t in a.tags"
          :key="t"
          color="green-2"
          text-color="green-10"
          class="q-mr-xs"
          >{{ t }}</q-badge
        >
      </div>

      <div v-html="html" class="article-body" />

      <div v-for="g in linkGroups" :key="g.label" class="q-mt-md">
        <b>{{ g.label }}:</b>
        <q-chip v-for="i in g.items" :key="i.id" dense color="grey-3">{{
          i.name
        }}</q-chip>
      </div>

      <div v-if="a.related.length" class="q-mt-md">
        <b>Связанные статьи:</b>
        <div v-for="r in a.related" :key="r.id">
          <router-link :to="`/knowledge/${r.id}`">{{ r.title }}</router-link>
        </div>
      </div>
    </template>
  </q-page>
</template>

<script setup>
import { computed, ref, watch } from "vue";
import { useRoute } from "vue-router";
import { useQuasar } from "quasar";
import DOMPurify from "dompurify";
import { api, errText } from "../api";

const $q = useQuasar();
const route = useRoute();
const a = ref(null);

const LABELS = {
  crop_types: "Культуры",
  pests: "Вредители",
  diseases: "Болезни",
  preparations: "Препараты",
  tasks: "Работы",
};

const html = computed(() => DOMPurify.sanitize(a.value?.body || ""));
const linkGroups = computed(() =>
  !a.value
    ? []
    : Object.entries(LABELS)
        .map(([k, label]) => ({ label, items: a.value.links[k] || [] }))
        .filter((g) => g.items.length),
);

async function load(id) {
  try {
    a.value = (await api.get(`/knowledge/articles/${id}`)).data;
  } catch (e) {
    $q.notify({ type: "negative", message: errText(e) });
  }
}

watch(
  () => route.params.id,
  (id) => id && load(id),
  { immediate: true },
);
</script>

<style>
.article-body img {
  max-width: 100%;
  height: auto;
}
.article-body table {
  border-collapse: collapse;
}
.article-body td,
.article-body th {
  border: 1px solid #ccc;
  padding: 4px 8px;
}
</style>
