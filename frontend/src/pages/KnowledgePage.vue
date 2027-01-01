<template>
  <q-page padding>
    <div class="text-h6 q-mb-sm">База знаний</div>

    <q-input
      v-model="q"
      dense
      outlined
      debounce="400"
      clearable
      placeholder="Поиск по статьям"
      @update:model-value="load"
    >
      <template #prepend><q-icon name="search" /></template>
    </q-input>

    <q-select
      v-model="tag"
      :options="tags"
      clearable
      dense
      outlined
      label="Тег"
      class="q-mt-sm"
      @update:model-value="load"
    />

    <div class="text-caption text-grey q-my-sm">Найдено: {{ count }}</div>

    <q-list bordered separator>
      <q-item
        v-for="a in items"
        :key="a.id"
        clickable
        :to="`/knowledge/${a.id}`"
      >
        <q-item-section>
          <q-item-label>{{ a.title }}</q-item-label>
          <q-item-label caption lines="2">{{
            a.snippet || a.summary
          }}</q-item-label>
          <div class="q-mt-xs">
            <q-badge
              v-for="t in a.tags"
              :key="t"
              color="green-2"
              text-color="green-10"
              class="q-mr-xs"
              >{{ t }}</q-badge
            >
          </div>
        </q-item-section>
      </q-item>
    </q-list>
  </q-page>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { useQuasar } from "quasar";
import { api, errText } from "../api";

const $q = useQuasar();
const q = ref("");
const tag = ref(null);
const tags = ref([]);
const items = ref([]);
const count = ref(0);

async function load() {
  try {
    const { data } = await api.get("/knowledge/articles", {
      params: { q: q.value || "", tag: tag.value || undefined, limit: 50 },
    });
    items.value = data.items;
    count.value = data.count;
  } catch (e) {
    $q.notify({ type: "negative", message: errText(e) });
  }
}

onMounted(async () => {
  try {
    tags.value = (await api.get("/knowledge/tags")).data.map((t) => t.name);
  } catch (e) {
    /* список тегов не критичен */
  }
  load();
});
</script>
