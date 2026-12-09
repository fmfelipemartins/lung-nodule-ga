# Minuta — revisão transversal dos contratos B4–B8 (0.2)

**06/12/2026 · Projeto Lung Nodule GA / PPGCC-IFCE · Não vigente.**

Base: PR #30 integrado, `31725ecfda9c45b0ca9ebd253393757144c7c3a5`, encerramento administrativo [LNG-EVT0086](https://docs.google.com/spreadsheets/d/1511HRhUUEToCI4SlZRKPrtSzz7qdobdM9W8Ma5DEHpo/edit#gid=1512&range=A89:L89). Deliberações posteriores expressas pelo pesquisador em conversa: P002 A+C (referência posicional hipotética e sensibilidade a pareamentos alternativos); P010 dispensada como requisito interno autônomo, preservando histórico e obrigações aplicáveis. P001–P009: 9/9 deliberadas pelo pesquisador, validação acadêmica pendente. P010 não é concluída por verificação de conformidade. A dispensa não altera PP01–PP10/DC013, não autoriza tratamento, transferência ou publicação e não substitui permissões, condições de uso ou exigências éticas/institucionais aplicáveis. Nenhum aceite CB adicional, congelamento de split, execução real, acesso ao holdout, release ou autorização de merge decorre desta minuta.

## 1. Escopo e interpretação

A hipótese A+C foi aceita pelo pesquisador, não pelo orientador até esta elaboração. DC002 permanece: preservar avaliações separadamente, sem consenso. Igualdade de comprimentos não comprova correspondência semântica. A linha expandida é amostra tabular de referência operacional, não avaliação individual comprovada. As marginais são preservadas; associações conjuntas dependem do pareamento. A análise de sensibilidade, planejada no [plano de transição](../metodologia/PLANO_TRANSICAO_DADOS_REAIS.md), não recupera a distribuição clínica verdadeira. Não pressupor desalinhamento efetivo, equiprobabilidade de permutações ou independência. Preservar `semantic_alignment_confirmed=false`, unidades desconhecidas e rastreabilidade.

**Vigência condicionada:** o texto abaixo é uma proposta de substituição explícita dos requisitos de aceite indicados, não dos controles estruturais, interfaces ou testes históricos. Somente passa a reger aceites após ratificação acadêmica pertinente (em especial A+C), revisão contratual aprovada e formalização explícita autorizada; merge documental isolado não satisfaz essa condição. Até então vale o contrato anterior. Preservar IDs, CB-01–18, testes, estados e evidências históricas. Para qualquer operação, verificar custódia, escopo autorizado e obrigações aplicáveis; P010 não é mais um requisito interno autônomo candidato, sem dispensar exigências externas. Nenhuma autorização de execução real decorre desta revisão.

## 2. Redações candidatas dos dez critérios

Os adendos individuais aos cinco contratos contêm as mesmas redações abaixo. Cada -19 exige evidência pertinente, cada -20 auditoria e aceite explícito. A evidência CF05 permanece histórica, não reexecutada. Não alterar denominadores.

| Critério | Estado anterior e atual | Redação candidata |
|---|---|---|
| B4.6 / CB4-19 | Condicional | Validar identidade da entrada e custódia/escopo autorizado, reaproveitando a ingestão protegida B2/B3 quando pertinente; confirmar cardinalidade, integridade estrutural, ordem, tipos, valores, localizadores e reversibilidade das listas interpretadas. Exigir ratificação acadêmica da referência posicional A+C no recorte (inclusive geometria), sem declarar correspondência clínica, manter `semantic_alignment_confirmed=false` e plano de sensibilidade pré-especificado para a investigação pertinente. Não exigir comprovação impossível da correspondência como condição deste recorte, nem tratar a hipótese como prova. Reutilizar CF05 somente após auditoria de adequação. Se a hipótese for rejeitada, redesenhar contrato/recorte antes de avançar. |
| B4.7 / CB4-20 | Pendente | Auditar CB4-19 no escopo ratificado e obter aceite explícito; revisão textual, CI ou aceite do pesquisador da hipótese não satisfazem este critério por si. |
| B5.6 / CB5-19 | Condicional | Reavaliar a curadoria preserve-only-v0.1 reportada, após requisitos pertinentes de B4, preservando cardinalidade, tipos, valores, diagnósticos, localizadores e linhagem. Ratificar P003–P005; preservar código 5 desconhecido fora do domínio clínico de referência, multiplicidades e unidades/escalas nativas. Manter AC07 como limitação semântica; sua interpretação como impedimento absoluto à referência operacional seria substituída somente após ativação da revisão de CB4-19. Domínio de geração do código 5 é decisão separada; intervenções exigem manifesto e autorização. |
| B5.7 / CB5-20 | Pendente | Auditar política aplicável, reconciliação e evidências CB5-19; obter aceite formal, sem presumir autorização do piloto. |
| B6.6 / CB6-19 | Parcial | Validar recorte e representação tipada aprovada, complementar EDA local pertinente em treino autorizado, incluindo nominais, contingências, centroide e agrupamentos quando pertinentes; distinguir marginais de associações condicionadas à referência A+C. Não inferir unidades clínicas ou usar o holdout para ajuste. Preservar papel inicial de malignidade, IDs e centroide fora dos genes. |
| B6.7 / CB6-20 | Pendente | Obter parecer acadêmico do recorte e aceite das evidências CB6-19; não promover as demais representações nem concluir robustez a pareamentos antes da investigação. |
| B7.6 / CB7-19 | Condicional | Auditar SG01 exploratório, identidade do snapshot, grupos disjuntos, atribuições fixas e proporções-alvo 70/15/15 por paciente; preservar peso uniforme por anotação e vínculos. Congelar manifesto antes de ajuste adaptativo; registrar exposição histórica da EDA global, sem declarar holdout intocado. Cenários A+C preservam atribuições de paciente e partição; não selecionar split por resultado. |
| B7.7 / CB7-20 | Pendente | Obter aceite explícito do protocolo de segregação e da evidência de congelamento, com proteção da reserva. Não implica acesso ao holdout. |
| B8.6 / CB8-19 | Parcial | Consolidar evidências das etapas pertinentes, recibos, rastreabilidade, integridade, proteção e reconciliação de versões. Verificar compatibilidade B6/B7 e controles de acesso, sem afirmar isolamento absoluto; aproveitar evidências CF05/PR30 onde adequadas. Não repetir processamento sem autorização. |
| B8.7 / CB8-20 | Pendente | Auditar requisitos e obter aceite expresso de encerramento da Fundação; decisão de release separada, podendo permanecer sem release. Não autoriza piloto ou acesso ao holdout. |

## 3. Dependências e ativação

1. A aprovação de A+C pelo pesquisador não substitui ratificação acadêmica. Se Saulo rejeitar ou restringir a hipótese, revisar o recorte e contrato; sem consenso automático.
2. Ativar revisão semântica de CB4-19 explicitamente, não por inferência a partir de aprovação documental. A alteração correspondente de AC07 em B5 é condicional à ativação de CB4-19; não suprimir diagnóstico/flag nem mudar curadoria ou dados. B4–B8 5/7 cada, 47/57 no total.
3. P010 dispensada como item autônomo; controles de uso/custódia, condições externas aplicáveis, PP01–PP10 e DC013 preservados. Não exigir um novo encerramento formal de P010, não dispensar permissões. A autorização e a elegibilidade do tratamento/divulgação são verificações do escopo da operação; se houver impedimento ou incerteza material, interromper a operação e encaminhar para esclarecimento.
4. Coordenar B6/B7: nenhuma EDA nova orientando ajuste fora de treino autorizado; auditoria/congelamento do split sem usar a reserva como ajuste. Não exigir circularmente EDA adaptativa para congelar o split. Não repetir operações históricas para produzir novo recibo sem necessidade e autorização.
5. Portão real candidato: identidade/proveniência adequadas ao recorte, hipótese operacional e escopo semântico ratificados, curadoria e critérios pertinentes, proteção e condições aplicáveis, protocolo pré-especificado, split congelado, autorização específica. Recomenda-se fechar Fundação antes do piloto; nenhuma exceção autorizada. Sensibilidade integra protocolo de investigação, não comprovação de correspondência nem pré-requisito de execução circular.
6. Se revisão não for ratificada e formalmente ativada, critérios anteriores continuam aplicáveis. Nenhuma aprovação de Saulo, alteração de código, teste, processamento de dados reais ou holdout nesta elaboração.

## 4. Referências canônicas da baseline PR #30

| Contrato | Blob original |
|---|---|
| [CONTRATO_DE_EXPANSAO.md](CONTRATO_DE_EXPANSAO.md) | `5469aae20acc08fd923bfbedc3d6d78af4fe6c4f` |
| [CONTRATO_DE_CURADORIA.md](CONTRATO_DE_CURADORIA.md) | `20153990deae3db8e37d04ff6d0e9574bb65915a` |
| [CONTRATO_EDA_REPRESENTACAO.md](CONTRATO_EDA_REPRESENTACAO.md) | `27aaa1d3f19b9cbcf02173a5c2d56d52f76effee` |
| [CONTRATO_DE_SEGREGACAO.md](CONTRATO_DE_SEGREGACAO.md) | `8a9903b95fee6778c5497e6b7961d49c9ffe0d0c` |
| [CONTRATO_DE_CONSOLIDACAO.md](CONTRATO_DE_CONSOLIDACAO.md) | `8f32e71c321dd29ef4ca22d14e0e7b44c4d9c08b` |

A versão anterior deste adendo é preservada no commit `31725ecfda9c45b0ca9ebd253393757144c7c3a5`. Ver [decisões](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md), [roadmap](../governanca/ROADMAP_DO_PROJETO.md) e [política](../governanca/POLITICA_PROTECAO_DADOS.md).

## Adendo local ENT-06.5-FINAL — recorte exploratório do protótipo

O pesquisador responsável ratificou provisoriamente A+C, R-GEO, uma amostra por anotação, curadoria `preserve-only`, segregação por paciente 70:15:15, proteção do holdout e o protocolo experimental implementado. Este registro preserva as redações históricas e delimita a revisão interna ao protótipo. A discussão acadêmica definitiva com o orientador foi programada para depois da etapa 08.

Para este recorte, a revisão de CB4-19 prevê que o aceite provisório do pesquisador substitua a ratificação do orientador **somente quando a autoridade responsável documentar que a ratificação era uma exigência interna de planejamento**. Onde a aprovação acadêmica ou institucional for obrigatória, continua exigida a evidência correspondente. A revisão da regra interna pode ser registrada agora. A aplicação ao processamento real e o aceite do critério continuam condicionados às evidências abaixo. `semantic_alignment_confirmed = false`, a incerteza sobre unidades geométricas e as limitações semânticas permanecem. A investigação aprofundada de licenciamento fica fora das entregas do protótipo. As condições obrigatórias de uso, ética e autorização da operação continuam aplicáveis.

| Critério | Evidência conciliada | Condição ou decisão remanescente |
|---|---|---|
| CB4-19 | A+C aprovada provisoriamente para R-GEO pelo pesquisador. B2/B3 registram identidade e estrutura, e CF05 relata expansão posicional. | Documentar a aplicabilidade da alternativa interna e as condições de uso. Em operação autorizada, vincular a entrada e conferir cardinalidade, ordem, tipos, valores, localizadores e reversibilidade. |
| CB4-20 | A decisão metodológica exploratória está registrada. | Auditar a evidência efetiva de CB4-19 e obter seu aceite no escopo pertinente. O encerramento definitivo permanece em aberto. |
| CB5-19 | `preserve-only` ratificada para o protótipo e evidência histórica em CF05. | Vincular o snapshot admitido à curadoria e aos diagnósticos preservados. Conservar valores, tipos, posições e multiplicidades. |
| CB5-20 | A política de trabalho foi deliberada. | Obter aceite da evidência aplicada. O encerramento formal do bloco fica separado do aceite do protocolo. |
| CB6-19 | R-GEO e investigação exploratória aprovadas. CF05 registra EDA histórica de treino. | Verificar representação e escopo no treino autorizado. Complementos de representações semânticas e análises fora de R-GEO podem ficar para depois do protótipo. |
| CB6-20 | Recorte provisório registrado pelo pesquisador. | Auditar as evidências de R-GEO pertinentes ao piloto. O parecer acadêmico definitivo permanece para a discussão posterior, salvo exigência efetivamente aplicável. |
| CB7-19 | SG01 e proporções por paciente ratificados. Há relato de segregação histórica e de manifesto exploratório em CF05. | Comprovar equivalência das atribuições ou reconstruir sob autorização. Selar snapshot, manifesto e disjunção antes do ajuste. Registrar a EDA global anterior ao congelamento. |
| CB7-20 | Configuração de segregação delimitada e holdout preservado no protocolo. | Aceitar expressamente o congelamento verificado e delimitar o acesso do custodiante. Esse aceite continua necessário antes de o executor usar treino e validação reais. |
| CB8-19 | Recibos e consolidação validados artificialmente. CF05 e reconciliações posteriores fornecem evidências históricas condicionadas. | Confirmar recibos independentes, vinculação integral, custódia, autoridade e ausência de sobreposição no snapshot real autorizado. |
| CB8-20 | A infraestrutura do protótipo está disponível. | Auditar as evidências pertinentes de integração. Encerramento formal da Fundação, versão definitiva e release são deliberações separadas. |

As evidências de identidade, expansão, curadoria, recorte, congelamento, disjunção, autorização e custódia aplicáveis à operação são indispensáveis. CF05 e as validações artificiais podem ser reaproveitados nos respectivos escopos. Nenhum critério é dado como integralmente atendido nesta regularização, e o denominador da Fundação permanece 47/57.

### Congelamento e atos a preparar em custódia

Uma vez comprovadas as condições obrigatórias de uso, auditar `SG01-sha256-v0.1`, semente `20261206`, pesos 70:15:15 e grupos por `Patient ID`. Conferir identidade do snapshot e equivalência das atribuições históricas. Se for indispensável reconstruí-las, manter a configuração ratificada e registrar a comparação e as divergências. Selar o manifesto integral com o custodiante, fora da interface científica. Entregar somente treino e validação, com recibos independentes e atestação de disjunção vinculada ao congelamento. A EDA global anterior permanece registrada.

| Minuta de ato | Elementos a vincular na emissão |
|---|---|
| `execute_protected_pilot` | Identidade e vigência do ato, emissor independente, finalidade local, destino único, configuração e impressão digital do código. Vincular snapshot e SG01 congelados, decisões aplicáveis e recibos independentes de treino e validação. |
| `verify_protected_pilot` | Ato próprio, vigência, execução selada e SHA-256 efetivo de seu manifesto. Autoriza recálculo a partir do acervo, sem repetir geração ou ajuste. |
| `view_protected_pilot` | Ato próprio, vigência, execução selada e SHA-256 efetivo de seu manifesto. Limita a operação à visualização local autorizada de agregados. |

As três minutas estão sem emissão. Para a minuta de execução, o commit de referência conferido é `14d2f9d9778a9e5fb37e0dd7d9c8a89abacc2831`, a configuração é `240eeb8e920a005e678c0ec4609bb8159c41c0dbeafdddfc64713dd6df9e1a1e` e a impressão digital de código e contratos de entrada é `ea4d5656ddd30267de7392cc30dc3a3f286aecbb21463e565a644d426ce98eb8`. A deliberação do pesquisador está no [registro científico](../governanca/REGISTRO_DE_DECISOES_CIENTIFICAS.md#deliberação-do-pesquisador--ent-065-final), cujo SHA-256 conferido nesta revisão é `d7eb9c2e808e7f14840af4e505e613972af5fa8257417f98ce6996a1347becb4`. Ficam sem preenchimento o snapshot real, o manifesto congelado, os recibos, a evidência de aplicabilidade da ratificação interna, a autorização de uso e a aprovação efetiva da custódia. As minutas de recálculo e visualização ficam sem execução ou manifesto reais vinculados.

Para a execução, o perfil exploratório exige referências independentes ao aceite do pesquisador e à verificação de que a ratificação era somente interna, além das referências contratuais, de uso e de custódia. Se houver exigência acadêmica obrigatória, aplica-se o perfil com ratificação acadêmica documentada. Sem evidência de uso aplicável ou sem SG01 selado, manter a minuta sem emitir o ato e sem abrir a origem. Os atos de recálculo e visualização só podem ser vinculados ao manifesto efetivamente produzido. A autoridade instaladora mantém os pins do registro de máquina separados da conta executora.

### Provisionamento manual da custódia em Windows

**Procedimento histórico:** este perfil administrativo antecede a simplificação de 06.6 abaixo e não é requisito interno obrigatório do protótipo local. Substitua o marcador de caminho pelo checkout aprovado antes de usar o exemplo; o caminho pessoal original permanece somente na cópia local.

O pesquisador responsável designa o custodiante, a conta executora padrão e a autoridade administradora independente. O custodiante registra a classificação dos materiais, o destino autorizado do backup e os prazos de retenção e descarte. As permissões da sessão de 06.5-FINAL não permitiram verificar ou aplicar a política administrativa de NTFS. O procedimento a seguir cria somente diretórios vazios com direitos iniciais para Administradores e SYSTEM. Use PowerShell 7 elevado, na raiz do checkout, e confira o destino antes de executar.

```powershell
$ErrorActionPreference = 'Stop'
$token = [Security.Principal.WindowsPrincipal]::new([Security.Principal.WindowsIdentity]::GetCurrent())
if (-not $token.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)) {
    throw 'Abra o PowerShell 7 com privilégios administrativos.'
}
$checkout = (Resolve-Path -LiteralPath '.').ProviderPath
$parent = Split-Path -Parent $checkout
$root = Join-Path $parent 'lung-nodule-ga-real-private'
if ($checkout -ne '<caminho absoluto do checkout aprovado>' -or
    (Test-Path -LiteralPath $root) -or
    [IO.DriveInfo]::new([IO.Path]::GetPathRoot($parent)).DriveFormat -ne 'NTFS') {
    throw 'Checkout, volume ou destino incompatível. Não altere uma custódia preexistente.'
}
for ($directory = [IO.DirectoryInfo]::new($parent); $null -ne $directory; $directory = $directory.Parent) {
    if ((Get-Item -LiteralPath $directory.FullName -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) {
        throw 'Há um redirecionamento no caminho da custódia.'
    }
}

$admins = [Security.Principal.SecurityIdentifier]::new('S-1-5-32-544')
$system = [Security.Principal.SecurityIdentifier]::new('S-1-5-18')
$inherit = [Security.AccessControl.InheritanceFlags]::ContainerInherit -bor [Security.AccessControl.InheritanceFlags]::ObjectInherit
$acl = [Security.AccessControl.DirectorySecurity]::new()
$acl.SetOwner($admins)
$acl.SetAccessRuleProtection($true, $false)
foreach ($sid in @($admins, $system)) {
    $acl.AddAccessRule([Security.AccessControl.FileSystemAccessRule]::new($sid, 'FullControl', $inherit, 'None', 'Allow'))
}
foreach ($path in @($root, (Join-Path $root 'authority'), (Join-Path $root 'inputs'))) {
    [IO.FileSystemAclExtensions]::CreateDirectory([IO.DirectoryInfo]::new($path), $acl) | Out-Null
    $applied = Get-Acl -LiteralPath $path
    $rules = $applied.GetAccessRules($true, $true, [Security.Principal.SecurityIdentifier])
    if ((Resolve-Path -LiteralPath $path).ProviderPath -ne $path -or
        ((Get-Item -LiteralPath $path -Force).Attributes -band [IO.FileAttributes]::ReparsePoint) -or
        -not $applied.AreAccessRulesProtected -or $applied.GetOwner([Security.Principal.SecurityIdentifier]).Value -ne $admins.Value -or
        $rules.Count -ne 2 -or @($rules | Where-Object {
            $_.IdentityReference.Value -notin @($admins.Value, $system.Value) -or
            $_.AccessControlType -ne 'Allow' -or
            ($_.FileSystemRights -band [Security.AccessControl.FileSystemRights]::FullControl) -ne
            [Security.AccessControl.FileSystemRights]::FullControl
        }).Count -ne 0) {
        throw 'A ACL aplicada divergiu. Mantenha a raiz sem dados até correção administrativa.'
    }
}
```

Com as contas efetivamente designadas, conceder à conta executora somente a travessia necessária, a leitura do ato e dos dois pacotes autorizados e a criação e escrita nos destinos exclusivos que ela criar. Manter a manutenção de `authority`, dos recibos de entrada e dos pins em `HKLM\SOFTWARE\LungNoduleGA\ProtectedPilot\Grants` sob a autoridade administradora. Antes da admissão, usar canários artificiais sob os tokens reais de execução e custódia para confirmar as leituras permitidas, a criação de um destino novo e a recusa de sobrescrita de destino, de alteração das entradas e de gravação de pins pelo executor.

Escolher um destino de backup independente, explicitamente aprovado, com acesso protegido e fora de sincronização ou publicação automática. Registrar responsáveis, retenção e descarte. Para testar a restauração, copiar um canário artificial para o destino provisionado, restaurá-lo em uma pasta de teste protegida e comparar os três resultados de `Get-FileHash -Algorithm SHA256 -LiteralPath <caminho-do-canario>`. As pastas e o canário devem ser exclusivos do teste. Registrar o resultado antes de usar o procedimento com material real.

## Perfil local do protótipo 06.6 (08/12/2026)

A deliberação expressa do pesquisador dispensa, para o perfil local, contas adicionais, autoridades em contas distintas e provisionamento em HKLM. O procedimento anterior fica disponível para cenários que o exijam. A execução local usa conta comum, raiz privada vinculada à autorização do pesquisador e um único registro de autorização que cobre a preparação, a execução e a leitura de agregados. As condições obrigatórias de uso, ética e aprovação institucional ou acadêmica aplicáveis à operação continuam exigidas. A autorização desta adequação tecnológica ainda não habilita tratamento real.

Obter a autorização expressa para o escopo completo com o SHA-256 do CSV original previamente registrado em custódia. A preparação confere essa impressão antes de interpretar os bytes. O enquadramento ético permanece não determinado e é tratado no âmbito documental e acadêmico, fora da admissão tecnológica do perfil local. As obrigações externas efetivamente aplicáveis continuam sob responsabilidade do pesquisador. Manter a raiz em armazenamento local, fora do repositório e de pastas sincronizadas, acessível à conta comum autorizada. Reaproveitar a raiz existente se o próprio usuário comprovar acesso e privacidade. Se necessário, usar uma pasta dedicada no perfil local dessa conta, sem elevação. Manter os resultados e qualquer cópia de notebook com saídas reais sob a mesma custódia.

### Execução local autorizada

Abra `.\.venv\Scripts\python.exe -B` na raiz do projeto. Use uma raiz absoluta representada por `Path` e guarde em `authority/<id>.json` o registro abaixo em JSON canônico. Use identificadores opacos. O pesquisador deve aprovar expressamente o SHA-256 dos bytes desse registro. A impressão vincula a aprovação ao conteúdo exato.

```python
from hashlib import sha256
from pathlib import Path

from lung_nodule_ga.pilot_local import (
    VERSION, execute_local_pilot, local_code_sha256, open_local_archive, prepare_local_inputs,
)
from lung_nodule_ga.integrated_persistence import _bytes

root = Path(r"<raiz privada absoluta>")
approval = {
    "version": VERSION,
    "authorization_id": "<id>",
    "issuer_id": "<id opaco do pesquisador>",
    "valid_from": "<início ISO 8601 em UTC>",
    "valid_until": "<fim ISO 8601 em UTC>",
    "run_name": "pilot-real-06-6",
    "source_id": "<id opaco da origem>",
    "source_commit": "<SHA Git de base>",
    "private_root": str(root),
    "code_sha256": local_code_sha256(),
    "csv_sha256": "<SHA-256 registrado do CSV original>",
    "historical_manifest_sha256": "<SHA-256 canônico do SG01 histórico>",
}
approval_bytes = _bytes(approval)
approval_file = root / "authority" / (approval["authorization_id"] + ".json")
approval_file.parent.mkdir(exist_ok=True)
with approval_file.open("xb") as stream:
    stream.write(approval_bytes)
candidate_sha256 = sha256(approval_bytes).hexdigest()
```

Use `None` em `historical_manifest_sha256` somente se a reconstrução com SG01 já estiver autorizada e a ausência de impressão histórica comparável tiver sido registrada. Uma divergência com a impressão histórica fornecida interrompe a preparação. A custódia mantém o manifesto integral de atribuições separado dos pacotes. O executor recebe somente os pacotes de treino e validação, com recibos, disjunção de pacientes e selo verificados. O congelamento mantém 70:15:15 por paciente, semente `20261206` e a ressalva sobre a EDA global anterior.

Com a impressão expressamente aprovada, execute a sequência abaixo. Para reaproveitar SG01 já selado na mesma custódia, passe diretamente ao executor com o par `snapshot_sha256` e `seal_sha256` já verificado. O nome da execução deve estar livre. Conserve o recibo terminal para auditoria.

```python
approval_sha256 = "<SHA-256 aprovado do registro de autorização>"
seal = prepare_local_inputs(root, approval["authorization_id"], approval_sha256, Path(r"<CSV original absoluto>"))
receipt = execute_local_pilot(root, approval["authorization_id"], approval_sha256, **seal)
```

Com recibo `COMPLETED`, a chamada abaixo fornece somente a projeção agregada para visualização em uma cópia privada do notebook. O notebook artificial validado permanece como evidência separada.

```python
summary = open_local_archive(root, approval["authorization_id"], approval_sha256, receipt["manifest_sha256"])
```
