import { route } from "quasar/wrappers";
import {
  createRouter,
  createWebHistory,
  createWebHashHistory,
} from "vue-router";
import routes from "./routes";

export default route(function () {
  return createRouter({
    scrollBehavior: () => ({ left: 0, top: 0 }),
    routes,
    history: window.Capacitor ? createWebHashHistory() : createWebHistory(),
  });
});
