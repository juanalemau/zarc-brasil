// Erros no formato "problem details" (RFC 9457), plano §8.3.
import type { Context } from "hono";

const TIPOS: Record<number, string> = {
  400: "parametro-invalido",
  404: "nao-encontrado",
  503: "indisponivel",
  500: "erro-interno",
};

export class ErroApi extends Error {
  constructor(
    public status: 400 | 404 | 500 | 503,
    public titulo: string,
    public detalhe: string,
    public extra: Record<string, unknown> = {},
  ) {
    super(detalhe);
  }
}

export function problema(c: Context, e: ErroApi) {
  const origem = new URL(c.req.url).origin;
  return c.body(
    JSON.stringify({
      type: `${origem}/docs#erros-${TIPOS[e.status] ?? "erro"}`,
      title: e.titulo,
      status: e.status,
      detail: e.detalhe,
      ...e.extra,
    }),
    e.status,
    { "Content-Type": "application/problem+json; charset=utf-8", "Cache-Control": "no-store" },
  );
}
