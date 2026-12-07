# Registro de reconciliação tecnológica T3.5 — G-T3.5-E

**Data:** 07/12/2026. **Estado:** reconciliação parcial; CT3.5-15 e encerramentos T3.5/T3 pendentes. **Autorização:** pesquisador, G-T3.5-D e G-T3.5-E; sem release, dados reais, holdout ou execução T4–T6.

## Identidade e aceite

| Elemento | SHA |
|---|---|
| Baseline | ddc5cec7ad6d3e43df0317c384f60f5c8c941cf8 |
| Candidato original | 4f531ca4e74bf90e2f91df0559fbd955a5f0d767 |
| Complementar | c8c46266cf24d2f651164f00953b7c8ed53626a8 |
| Candidato final | 6bab5d38758903bd246033d6226253a2d2438e71 |
| Merge PR #35 | bfa29c0eebb84f662aeed5f453cd84ca8c5d0a13 |
| Árvore integrada | 570fb95033a56c66e432c2813544719a544af0b2 |

Merge protegido pelo SHA candidato; pais baseline e final conferidos; 93/93 blobs históricos (SHA, tipo, modo), oito adições, 101 blobs, 111 entradas, árvores candidato/merge idênticas, duas minutas intactas (81d5fd262eaeba01e24f454a715b3b186987b936, 02c2560cc6a074384db9ecbff7027ed5f05811eb). CT3.5-01–14 aceitos pelo pesquisador; condição CT01 satisfeita. CT06 e CT14 com ressalvas; CT15 pendente.

## Evidências executáveis

| CI | Ubuntu | Windows | Resultado |
|---|---|---|---|
| [35](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47874085546) | 992/992, 162,74 s | 992/992, 144,85 s | Aprovada |
| [36](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47904898050) | 995/997, 103,16 s | 995/997, 139,12 s | Reprovada; dois oráculos de código de erro |
| [37](https://github.com/fmfelipemartins/lung-nodule-ga/actions/runs/47908599174) | 997/997, 116,17 s | 997/997, 139,76 s | Aprovada |

CI36: test_late_nominal_receipt e test_full_integrated_study esperavam INT-E003, guarda canônico devolveu TYP-E001; duas expectativas corrigidas sem alteração de motor ou orçamento. Falhas preservadas. CI37: 900 IDs históricos, 92 originais T3.5 e 5 novos; mesmos IDs em ambas plataformas; CI no candidato, não no SHA merge. CI35×37 por plataforma: RGEO 755, TYPED 4354, nominal 5056, escala 2172, todos 12.337 campos numéricos exatos; 24.674 no total. Entre plataformas: 7215/7228 exatos, 13 dentro de 1e-12, máximo absoluto 2,220446049250313e-16 e relativo 4,907852536304543e-16. CI32/34×37 históricos 11.728/11.728 exatos; SEM/MIX integrado×T3.4, 24 braços/controles e 4304/4304 campos exatos por plataforma. Tempos, ambiente e novos campos segregados; fixture declarativamente diferente. Não identidade binária de genótipos.

## Orçamento, recibos e limites

Por plataforma na CI37: 33 evoluções (12 nominal, 3 replay, 18 escala), 2016 propostas válidas, 513024 distâncias fitness, limite Pareto 59280; 91 populações/1552 linhas; 980 tentativas baseline, 976 aceitas, 4 rejeitadas; 528768 componente-linha GMM; 41 relatórios, 4313088 distâncias qualidade, 227840 contingências; 48 discriminações, 67840 kNN, 68608000 gradiente, 33920 pares AUC; 21 preparações e 15 ajustes, 20736 médias MIX, 46656 produtos e 10 fatorizações. Reserva unitária estática dentro dos tetos, sem ledger integral. 14 recusas de fachada e 11 analíticas por plataforma, zero chamadas nativas instrumentadas. Preflight separa preparo de motores posteriores; não garante zero transformação preparatória anterior. Pareamento P0/P1/P2 e manual reversível, marginais preservadas, rho 1→−0,5, W1=0; sem recibo derivado da Fundação ou confirmação semântica real. Persistência 5 arquivos, Ubuntu 220634 bytes, Windows 220616 bytes; inventários e recibos consistentes, raiz autorizada explícita, falhas combinadas testadas. Sem recuperação externa dos bytes temporários, autenticação, ACL ou garantia de durabilidade. Memória não medida, tempos não benchmark estatístico. AT3.5-01–05 favoráveis com ressalvas aceitas; TI01–19 evidenciadas, TI20 reconciliação pendente. Ver contrato e plano T3.5.

## Custódia privada e matriz

[Acervo](https://drive.google.com/drive/folders/1moZ0aK6JGlvFQ2s4dB69temI3lzoH8Ow); [manifesto](https://docs.google.com/document/d/1VUuWA2z99n0XPWRzobvnRNtCWA-J5cXHTSgqws8PcdA/edit); [parecer](https://docs.google.com/document/d/1dc7OVuuA_fDJCS6wh_tHhXhWj_zhvI813_p0BVw130Q/edit); [LNG-EVT0098](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A101:L101). 612 marcadores sanitizados em seis documentos (254 CI35, 92 CI36 inclusive dois marcadores de falha, 266 CI37), 1.907.121 bytes UTF-8/LF; hashes textuais após releitura idênticos, proprietário exclusivo. Documentos editáveis, não logs integrais; triagem por padrões não certifica anonimização. Matriz: evento tecnológico no Diário, painel atualizado preservando fotografia anterior; não preencher IDs científicos ou duplicar replays/ambientes como experimentos. 35 PRs integrados, 997 casos distintos, 37.843 aprovações acumuladas e 83/87 suítes completas (aritmética da série anterior). Fundação 47/57, T3 formal 4/5, F1–F7 científicas Proposta, P001–P009 validação acadêmica pendente, P010 apenas dispensa interna.

## Reconciliação restante e limites

GitHub: implementação integrada e auditada; esta revisão documental deve passar por fluxo versionado separado, sem merge presumido. Drive: custódia e parecer verificados. Sheets: evento e painel relidos; inspeção visual nativa não realizada. VS Code: exigir recibo local do fast-forward controlado e working tree limpa, sem acesso independente à máquina. ChatGPT: contexto atual e fontes canônicas identificadas; não presumir atualização dos anexos antigos; confirmar estratégia de consulta canônica. Encerrar CT3.5-15, T3.5 e T3 somente mediante parecer final e aceite expresso. Não autoriza T4–T6, dados reais, holdout, release, alteração científica ou aprovação acadêmica.
