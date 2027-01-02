<template>
  <q-page padding>
    <q-btn
      flat
      dense
      icon="arrow_back"
      label="К растениям"
      to="/garden"
      class="q-mb-sm"
    />

    <div v-if="!p" class="row justify-center q-pa-lg">
      <q-spinner color="green-8" size="2em" />
    </div>

    <template v-else>
      <q-img
        v-if="p.photo"
        :src="mediaUrl(p.photo)"
        style="width: 100%; max-height: 340px; border-radius: 12px"
        fit="cover"
        class="q-mb-md"
      />

      <div class="text-h6">
        {{ p.crop }}<span v-if="p.variety"> «{{ p.variety }}»</span>
      </div>
      <div class="text-caption text-grey">{{ p.crop_category }}</div>

      <q-list bordered separator class="q-mt-md">
        <q-item v-if="p.plot">
          <q-item-section>
            <q-item-label caption>Участок</q-item-label>
            {{ p.plot }}
            <div v-if="p.plot_description" class="text-caption text-grey">
              {{ p.plot_description }}
            </div>
          </q-item-section>
        </q-item>
        <q-item>
          <q-item-section>
            <q-item-label caption>Количество</q-item-label>
            {{ p.quantity }} шт.
          </q-item-section>
        </q-item>
        <q-item v-if="p.planted_at">
          <q-item-section>
            <q-item-label caption>Дата посадки</q-item-label>
            {{ ru(p.planted_at) }}
          </q-item-section>
        </q-item>
        <q-item>
          <q-item-section>
            <q-item-label caption>Состояние</q-item-label>
            {{ p.status_display }}
          </q-item-section>
        </q-item>
      </q-list>

      <div v-if="p.notes" class="q-mt-md">
        <b>Заметки</b>
        <div class="html-content" v-html="renderHtml(p.notes)" />
      </div>

      <div v-if="p.crop_description" class="q-mt-md">
        <b>О культуре</b>
        <div class="html-content" v-html="renderHtml(p.crop_description)" />
      </div>

      <div v-if="p.pests.length" class="q-mt-md">
        <b>Возможные вредители:</b>
        <q-chip
          v-for="x in p.pests"
          :key="x"
          dense
          size="sm"
          color="orange-1"
          text-color="orange-9"
          >🐛 {{ x }}</q-chip
        >
      </div>
      <div v-if="p.diseases.length" class="q-mt-md">
        <b>Возможные болезни:</b>
        <q-chip
          v-for="x in p.diseases"
          :key="x"
          dense
          size="sm"
          color="red-1"
          text-color="red-9"
          >🦠 {{ x }}</q-chip
        >
      </div>
    </template>
  </q-page>
</template>

<script setup>
import { ref, watch } from "vue";
import { useRoute } from "vue-router";
import { useQuasar } from "quasar";
import { api, errText } from "../api";
import { mediaUrl, ru } from "../utils";
import { renderHtml } from "../html";

const $q = useQuasar();
const route = useRoute();
const p = ref(null);

async function load(id) {
  p.value = null;
  try {
    p.value = (await api.get(`/garden/plants/${id}`)).data;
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
