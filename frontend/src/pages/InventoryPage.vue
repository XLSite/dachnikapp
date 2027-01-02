<template>
  <q-page padding>
    <div class="page">
      <div class="row items-center q-mb-md">
        <div class="page-title col">Склад</div>
        <q-btn
          color="primary"
          icon="add"
          label="Приход"
          no-caps
          unelevated
          @click="openAdd()"
        />
      </div>

      <q-input
        v-model="filter"
        dense
        outlined
        clearable
        placeholder="Поиск препарата"
        class="q-mb-md"
      >
        <template #prepend><q-icon name="search" /></template>
      </q-input>

      <div class="card">
        <q-list separator>
          <q-item
            v-for="p in filtered"
            :key="p.id"
            clickable
            :to="`/inventory/${p.id}`"
          >
            <q-item-section>
              <q-item-label class="text-weight-medium">{{
                p.name
              }}</q-item-label>
              <q-item-label caption>
                {{ p.kind
                }}<span v-if="p.waiting_days">
                  · ожидание {{ p.waiting_days }} дн.</span
                >
              </q-item-label>
            </q-item-section>
            <q-item-section side>
              <q-badge :color="p.is_low ? 'orange' : 'green'" rounded>
                {{ p.stock }} {{ p.unit }}
              </q-badge>
              <q-item-label caption v-if="p.min_stock"
                >мин. {{ p.min_stock }}</q-item-label
              >
            </q-item-section>
            <q-item-section side>
              <q-btn round flat dense icon="add" @click.stop="openAdd(p.id)">
                <q-tooltip>Добавить приход</q-tooltip>
              </q-btn>
            </q-item-section>
          </q-item>
          <q-item v-if="!filtered.length">
            <q-item-section class="text-grey">Ничего не найдено</q-item-section>
          </q-item>
        </q-list>
      </div>
    </div>

    <q-dialog v-model="addOpen">
      <q-card style="width: 420px; max-width: 96vw" class="card">
        <q-card-section class="page-title">Движение по складу</q-card-section>
        <q-form @submit="save">
          <q-card-section class="q-gutter-sm">
            <q-select
              v-model="form.preparation_id"
              :options="prepOptions"
              emit-value
              map-options
              label="Препарат"
              outlined
              dense
              :rules="[(v) => !!v || 'Выберите препарат']"
            />
            <q-select
              v-model="form.type"
              :options="types"
              emit-value
              map-options
              label="Операция"
              outlined
              dense
            />
            <q-input
              v-model.number="form.quantity"
              type="number"
              step="any"
              label="Количество"
              outlined
              dense
              :rules="[(v) => (v !== '' && v !== null) || 'Укажите количество']"
            />
            <q-input
              v-if="form.type === 'in'"
              v-model.number="form.price"
              type="number"
              step="any"
              label="Цена за всё количество, ₽"
              outlined
              dense
            />
            <q-input
              v-model="form.on_date"
              type="date"
              label="Дата"
              outlined
              dense
            />
            <q-input
              v-if="form.type === 'in'"
              v-model="form.expires_at"
              type="date"
              label="Годен до"
              outlined
              dense
            />
            <q-input
              v-if="form.type === 'in'"
              v-model="form.shop"
              label="Магазин"
              outlined
              dense
            />
          </q-card-section>
          <q-card-actions align="right">
            <q-btn flat label="Отмена" v-close-popup no-caps />
            <q-btn
              type="submit"
              color="primary"
              label="Сохранить"
              :loading="saving"
              no-caps
              unelevated
            />
          </q-card-actions>
        </q-form>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { computed, onMounted, ref } from "vue";
import { useQuasar } from "quasar";
import { api, errText } from "../api";
import { ymd } from "../utils";

const $q = useQuasar();
const items = ref([]);
const filter = ref("");
const addOpen = ref(false);
const saving = ref(false);

const types = [
  { label: "Приход (покупка)", value: "in" },
  { label: "Расход", value: "out" },
  { label: "Корректировка (+/−)", value: "adjust" },
];

const emptyForm = () => ({
  preparation_id: null,
  type: "in",
  quantity: null,
  price: null,
  on_date: ymd(new Date()),
  expires_at: null,
  shop: "",
});
const form = ref(emptyForm());

const filtered = computed(() => {
  const q = filter.value.trim().toLowerCase();
  return items.value.filter((p) => !q || p.name.toLowerCase().includes(q));
});
const prepOptions = computed(() =>
  items.value.map((p) => ({ label: `${p.name} (${p.unit})`, value: p.id })),
);

async function load() {
  try {
    items.value = (await api.get("/inventory/preparations")).data;
  } catch (e) {
    $q.notify({ type: "negative", message: errText(e) });
  }
}

function openAdd(id = null) {
  form.value = { ...emptyForm(), preparation_id: id };
  addOpen.value = true;
}

async function save() {
  saving.value = true;
  try {
    const f = form.value;
    await api.post("/inventory/movements", {
      preparation_id: f.preparation_id,
      type: f.type,
      quantity: f.quantity,
      price:
        f.type === "in" && f.price !== null && f.price !== "" ? f.price : null,
      on_date: f.on_date || null,
      expires_at: f.type === "in" ? f.expires_at || null : null,
      shop: f.type === "in" ? f.shop : "",
    });
    addOpen.value = false;
    $q.notify({ type: "positive", message: "Сохранено" });
    load();
  } catch (e) {
    $q.notify({ type: "negative", message: errText(e) });
  } finally {
    saving.value = false;
  }
}

onMounted(load);
</script>
