<template>
  <q-page padding>
    <div class="row items-center q-mb-sm">
      <div class="page-title col">Календарь работ</div>
      <q-btn
        flat
        color="green-8"
        icon="shopping_cart"
        label="Покупки"
        @click="openShop"
      />
    </div>

    <div ref="calEl"></div>

    <div class="q-mt-sm text-caption">
      <span class="q-mr-md">🔵 запланировано</span>
      <span class="q-mr-md">🟠 не хватает препаратов</span>
      <span class="q-mr-md">🔴 просрочено</span>
      <span class="q-mr-md">🟢 выполнено</span>
      <span>Запланированные работы можно перетаскивать.</span>
    </div>

    <!-- Карточка работы -->
    <q-dialog v-model="taskOpen">
      <q-card v-if="task" style="width: 560px; max-width: 96vw">
        <q-card-section>
          <div class="text-h6">{{ task.title }}</div>
          <div class="text-grey-8">
            {{ task.kind }} · <b>{{ task.status_display }}</b
            ><br />
            {{ ru(task.start)
            }}<span v-if="task.end"> — {{ ru(task.end) }}</span>
          </div>
        </q-card-section>

        <q-card-section class="q-pt-none">
          <div v-for="g in groups" :key="g.label">
            <span v-if="g.items.length"
              ><b>{{ g.label }}:</b> {{ g.items.join(", ") }}</span
            >
          </div>

          <q-markup-table
            v-if="task.preparations.length"
            flat
            dense
            class="q-mt-md"
          >
            <thead>
              <tr>
                <th class="text-left">Препарат</th>
                <th class="text-left">Дозировка</th>
                <th class="text-left">Расход</th>
                <th class="text-left">Склад</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="p in task.preparations" :key="p.name">
                <td>{{ p.name }}</td>
                <td>{{ p.dosage }}</td>
                <td>{{ p.amount }} {{ p.unit }}</td>
                <td>{{ p.enough ? "✅" : "⚠️" }} {{ p.stock }} {{ p.unit }}</td>
              </tr>
            </tbody>
          </q-markup-table>
          <div v-else class="text-grey q-mt-md">Препараты не указаны</div>

          <div v-if="task.harvest_safe_from" class="q-mt-md">
            Собирать урожай с: <b>{{ ru(task.harvest_safe_from) }}</b>
          </div>
          <div v-if="task.notes" class="q-mt-md">{{ task.notes }}</div>

          <div v-if="task.articles.length" class="q-mt-md">
            <b>База знаний:</b>
            <div v-for="a in task.articles" :key="a.id">
              <router-link
                :to="`/knowledge/${a.id}`"
                @click="taskOpen = false"
                >{{ a.title }}</router-link
              >
            </div>
          </div>
        </q-card-section>

        <q-card-actions align="right">
          <q-btn
            v-if="task.status === 'planned'"
            color="green-8"
            icon="check"
            label="Выполнено"
            @click="act('complete')"
          />
          <q-btn
            v-if="task.status === 'planned'"
            flat
            label="Пропустить"
            @click="act('skip')"
          />
          <q-btn flat label="Закрыть" v-close-popup />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <!-- Список покупок -->
    <q-dialog v-model="shopOpen">
      <q-card style="width: 520px; max-width: 96vw">
        <q-card-section>
          <div class="text-h6">🛒 Список покупок</div>
          <q-input
            v-model="until"
            type="date"
            label="Работы до"
            dense
            class="q-mt-sm"
            @update:model-value="loadShop"
          />
        </q-card-section>
        <q-card-section v-if="shop" class="q-pt-none">
          <q-markup-table v-if="shop.items.length" flat dense>
            <thead>
              <tr>
                <th class="text-left">Препарат</th>
                <th class="text-left">Купить</th>
                <th class="text-left">Нужно к</th>
                <th class="text-left">≈ ₽</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="i in shop.items" :key="i.id">
                <td>{{ i.name }}</td>
                <td>{{ i.to_buy }} {{ i.unit }}</td>
                <td>{{ ru(i.needed_by) }}</td>
                <td>{{ i.cost ?? "—" }}</td>
              </tr>
            </tbody>
          </q-markup-table>
          <div v-else>Всё необходимое есть в наличии ✅</div>
          <div v-if="shop.items.length" class="q-mt-md">
            <b>Итого: {{ shop.total_cost }} ₽</b>
          </div>
          <div v-if="shop.without_price.length" class="text-caption text-grey">
            Нет цены: {{ shop.without_price.join(", ") }}
          </div>
        </q-card-section>
        <q-card-actions align="right"
          ><q-btn flat label="Закрыть" v-close-popup
        /></q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { computed, onBeforeUnmount, onMounted, ref } from "vue";
import { useQuasar } from "quasar";
import { Calendar } from "@fullcalendar/core";
import dayGridPlugin from "@fullcalendar/daygrid";
import listPlugin from "@fullcalendar/list";
import interactionPlugin from "@fullcalendar/interaction";
import ruLocale from "@fullcalendar/core/locales/ru";
import { api, errText } from "../api";
import { inDays, ru, ymd } from "../utils";

const $q = useQuasar();
const calEl = ref(null);
let calendar = null;

const task = ref(null);
const taskOpen = ref(false);
const shop = ref(null);
const shopOpen = ref(false);
const until = ref(inDays(30));

const groups = computed(() =>
  !task.value
    ? []
    : [
        { label: "Культуры", items: task.value.crop_types },
        { label: "Растения", items: task.value.plants },
        { label: "Участки", items: task.value.plots },
        { label: "Вредители", items: task.value.pests },
        { label: "Болезни", items: task.value.diseases },
      ],
);

function nextDay(iso) {
  const d = new Date(`${iso}T00:00:00`);
  d.setDate(d.getDate() + 1);
  return ymd(d);
}

async function fetchEvents(info, ok) {
  try {
    const r = await api.get("/tasks/calendar", {
      params: { start: info.startStr, end: info.endStr },
    });
    ok(r.data);
  } catch (e) {
    $q.notify({
      type: "warning",
      message: "Нет сети и нет сохранённых данных за этот период",
    });
    ok([]);
  }
}

function refetch() {
  calendar?.refetchEvents();
}

async function onMove(info) {
  const e = info.event;
  let end = null;
  if (e.end) {
    const d = new Date(e.end);
    d.setDate(d.getDate() - 1);
    end = ymd(d);
  }
  if (end === ymd(e.start)) end = null;
  try {
    const r = await api.post(`/tasks/${e.id}/move`, {
      start: ymd(e.start),
      end,
    });
    if (r._queued) {
      $q.notify({
        message: "Нет сети: перенос сохранён и уйдёт при подключении",
      });
      refetch();
    }
  } catch (err) {
    info.revert();
    $q.notify({ type: "negative", message: errText(err) });
  }
}

async function openTask(id) {
  try {
    task.value = (await api.get(`/tasks/${id}`)).data;
    taskOpen.value = true;
  } catch (err) {
    $q.notify({ type: "negative", message: errText(err) });
  }
}

async function act(name) {
  if (
    name === "complete" &&
    !confirm("Отметить выполненной и списать препараты со склада?")
  )
    return;
  try {
    const r = await api.post(`/tasks/${task.value.id}/${name}`);
    taskOpen.value = false;
    if (r._queued) {
      $q.notify({
        message: "Нет сети: отметка сохранена и уйдёт при подключении",
      });
    }
    refetch();
  } catch (err) {
    $q.notify({ type: "negative", message: errText(err) });
  }
}

async function loadShop() {
  if (!until.value) return;
  try {
    shop.value = (
      await api.get("/inventory/shopping-list", {
        params: { until: until.value },
      })
    ).data;
  } catch (err) {
    $q.notify({
      type: "warning",
      message: "Нет сети и нет сохранённого списка покупок",
    });
  }
}

function openShop() {
  shopOpen.value = true;
  loadShop();
}

const onSynced = () => refetch();

onMounted(() => {
  calendar = new Calendar(calEl.value, {
    plugins: [dayGridPlugin, listPlugin, interactionPlugin],
    locale: ruLocale,
    firstDay: 1,
    height: "auto",
    editable: true,
    initialView: window.innerWidth < 700 ? "listMonth" : "dayGridMonth",
    headerToolbar: {
      left: "prev,next today",
      center: "title",
      right: "dayGridMonth,listMonth",
    },
    events: fetchEvents,
    eventClick: (i) => {
      i.jsEvent.preventDefault();
      openTask(i.event.id);
    },
    eventDrop: onMove,
    eventResize: onMove,
  });
  calendar.render();
  window.addEventListener("synced", onSynced);
});

onBeforeUnmount(() => {
  window.removeEventListener("synced", onSynced);
  calendar?.destroy();
});
</script>
