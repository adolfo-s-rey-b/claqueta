# 2. De dónde sale el compilador

**Problema.** Rattle se publica solo como código fuente. La guía oficial pide 32 GB de memoria y de cuatro a seis horas.

**Decisión.** Usar el binario de `mikamika06/rattleup`, del commit `3237c1496`, dentro de un contenedor aislado. No lo
fabricamos por nuestra cuenta: empezamos y cancelamos el 23 de diciembre de 2026, porque solo sumaría una confirmación más a
las que ya existen.

**Por qué confiar.** El proceso oficial es reproducible: el mismo código da el mismo binario. Además de `rattleup`, estos
proyectos declaran haberlo ejecutado y publican la misma huella, `f33002fb…5747e0`:

- `Decryptu/rattle-prebuilt`
- `oh-meh/rattle-unofficial-build`
- `Abreto/rattle-prebuilt`, dos veces en la misma máquina
- `fatihuzuntas/rattle-anything`, en un servidor alquilado
- `Ephemeral6/OpenSciLang`, con el registro de cada etapa

`tools/setup` comprueba la huella.

**Lo que no cubre.**

- Son declaraciones de terceros. No presenciamos esas fabricaciones.
- La huella compartida es la del compilador. La biblioteca estándar ya preparada y sus demostraciones guardadas vienen del
  paquete de `rattleup`, y solo comprobamos que el paquete es el que su autor publicó.
- Indica que el binario sale del código publicado. No dice que ese código sea seguro: Anthropic advierte que no está auditado.

**Al cambiar de versión.** Si Anthropic publica un binario oficial, usar ese. Si no, exigir que varios proyectos
independientes publiquen la misma huella antes de cambiar la de `tools/setup`.
