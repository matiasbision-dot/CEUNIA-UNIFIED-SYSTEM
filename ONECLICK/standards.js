export const STANDARDS = Object.freeze([
  Object.freeze({
    id: "food.pizza.standard",
    category: "food",
    aliases: ["pizza", "una pizza", "pizza comun", "muzarella", "muzzarella"],
    title: "Pizza estándar",
    summary: "1 pizza mozzarella estándar",
    details: ["Cantidad: 1", "Variedad: mozzarella", "Entrega: ubicación actual, si autorizás el acceso"],
    note: "Estándar inicial del piloto CEUNIA. El proveedor debe confirmar catálogo, tamaño, precio y disponibilidad.",
    locationRequired: true
  }),
  Object.freeze({
    id: "mcdonalds.combo.4.ar",
    category: "food_combo",
    aliases: ["combo cuatro", "combo 4", "el cuatro", "mcdonalds combo cuatro", "combo cuatro mcdonalds", "combo 4 mcdonalds", "combo 4 mc donalds"],
    title: "McDonald's · Combo 4",
    summary: "1 Big Mac + 1 Coca-Cola grande + 1 papas medianas",
    details: ["Big Mac: 1", "Coca-Cola: grande, 1", "Papas fritas: medianas, 1", "Entrega: ubicación actual, si autorizás el acceso"],
    note: "Estándar definido para el piloto por el fundador. La sucursal debe confirmar menú, precio y disponibilidad.",
    locationRequired: true
  })
]);

export function normalizeIntent(value) {
  return String(value ?? "")
    .toLocaleLowerCase("es-AR")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[’']/g, "")
    .replace(/[^a-z0-9\s]/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function resolveStandard(text) {
  const normalized = normalizeIntent(text);
  for (const standard of STANDARDS) {
    if (standard.aliases.some(alias => normalized === normalizeIntent(alias))) {
      return { kind: "standard", standard, normalized };
    }
  }
  if (/\b(combo|big mac|mcdonalds|mc donalds)\b/.test(normalized)) {
    return { kind: "needs_one_detail", question: "¿Qué combo o producto de McDonald's querés?", normalized };
  }
  if (/\b(pizza|muzarella|muzzarella)\b/.test(normalized)) {
    return { kind: "standard", standard: STANDARDS[0], normalized };
  }
  return { kind: "unmapped", normalized };
}
