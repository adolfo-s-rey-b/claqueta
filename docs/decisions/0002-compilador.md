# 2. De dónde sale el compilador

**Problema.** Rattle se publica solo como código fuente. La guía oficial pide 32 GB de memoria y de cuatro a seis horas.

**Decisión.** Usar el binario de `mikamika06/rattleup`, del commit `3237c1496`, dentro de un contenedor aislado.

**Por qué confiar.** El proceso oficial es reproducible. `rattleup` y `rattle-prebuilt` declaran haberlo ejecutado cada uno en su
equipo, y ambos publican un binario con la misma huella: `f33002fb…5747e0`. `rattle-libs` distribuye ese mismo binario.
`tools/setup` comprueba la huella. Eso indica que el binario sale del código publicado. No dice que ese código sea seguro.

**Pendiente.** Fabricarlo por nuestra cuenta y anotar aquí si la huella coincide.
