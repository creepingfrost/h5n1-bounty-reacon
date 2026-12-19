# H5N1 Bounty Recon Arsenal Registry

**Stav:** kandidátní katalog. Položka v katalogu není automaticky instalovaná, schválená ani povolená.

## Kritéria výběru
Funkčnost, jedinečný přínos, licence, vývojová aktivita, bezpečnost provozu, strojově čitelné I/O, reprodukovatelnost, resource nároky a výsledky laboratorních benchmarků. GitHub stars nejsou metrikou kvality.

Stavy: candidate, research, approved, integrated, enabled, rejected.

## A. Recon, DNS a asset discovery
| Projekt | Repository | Role |
|---|---|---|
| OWASP Amass | https://github.com/owasp-amass/amass | Mapování attack surface |
| Subfinder | https://github.com/projectdiscovery/subfinder | Pasivní subdomény |
| Assetfinder | https://github.com/tomnomnom/assetfinder | Objevování domén |
| dnsx | https://github.com/projectdiscovery/dnsx | DNS probing |
| httpx | https://github.com/projectdiscovery/httpx | HTTP probing |
| Naabu | https://github.com/projectdiscovery/naabu | Port discovery |
| ASNMap | https://github.com/projectdiscovery/asnmap | ASN vztahy |
| Alterx | https://github.com/projectdiscovery/alterx | Doménové varianty |
| ShuffleDNS | https://github.com/projectdiscovery/shuffledns | DNS enumerace |
| Pius | https://github.com/praetorian-inc/pius | Organizační asset discovery |
| SpiderFoot | https://github.com/smicallef/spiderfoot | OSINT automatizace |
| Findomain | https://github.com/Findomain/Findomain | Subdomain discovery |

## B. Web, crawling a HTTP
| Projekt | Repository | Role |
|---|---|---|
| OWASP ZAP | https://github.com/zaproxy/zaproxy | Proxy a DAST |
| ffuf | https://github.com/ffuf/ffuf | Web fuzzing |
| Feroxbuster | https://github.com/epi052/feroxbuster | Content discovery |
| Katana | https://github.com/projectdiscovery/katana | Crawling |
| gau | https://github.com/lc/gau | Historické URL |
| waybackurls | https://github.com/tomnomnom/waybackurls | Archivní URL |
| Arjun | https://github.com/s0md3v/Arjun | Objevování parametrů |
| Dalfox | https://github.com/hahwul/dalfox | XSS analýza |
| SQLmap | https://github.com/sqlmapproject/sqlmap | SQL injection výzkum |
| Nuclei | https://github.com/projectdiscovery/nuclei | Template detekce |
| Interactsh | https://github.com/projectdiscovery/interactsh | OOB interakce |
| WAFW00F | https://github.com/EnableSecurity/wafw00f | Identifikace WAF |
| WhatWeb | https://github.com/urbanadventurer/WhatWeb | Web fingerprinting |
| Wappalyzer | https://github.com/wappalyzer/wappalyzer | Technologie webu |

## C. API security
| Projekt | Repository | Role |
|---|---|---|
| WuppieFuzz | https://github.com/TNO-S3/WuppieFuzz | Coverage-guided API fuzzing |
| RESTler | https://github.com/microsoft/restler-fuzzer | Stateful REST fuzzing |
| Schemathesis | https://github.com/schemathesis/schemathesis | Property-based API testing |
| EvoMaster | https://github.com/WebFuzzing/evomaster | Automatické generování testů |
| GraphQLmap | https://github.com/s0md3v/GraphQLmap | GraphQL testování |
| InQL | https://github.com/doyensec/inql | GraphQL analýza |
| jwt_tool | https://github.com/ticarpi/jwt_tool | JWT analýza |
| 42Crunch API Audit | https://github.com/42Crunch/api-security-audit | OpenAPI audit |

## D. Fuzzing a protokoly
| Projekt | Repository | Role |
|---|---|---|
| AFL++ | https://github.com/AFLplusplus/AFLplusplus | Coverage-guided fuzzing |
| Honggfuzz | https://github.com/google/honggfuzz | Feedback-driven fuzzing |
| LibAFL | https://github.com/AFLplusplus/LibAFL | Fuzzing framework |
| boofuzz | https://github.com/jtpereyda/boofuzz | Protokolové fuzzing |
| AFLNet | https://github.com/aflnet/aflnet | Stateful network fuzzing |
| FuzzTest | https://github.com/google/fuzztest | C++ fuzzing |
| Jazzer | https://github.com/CodeIntelligenceTesting/jazzer | JVM fuzzing |
| Hypothesis | https://github.com/HypothesisWorks/hypothesis | Property-based testing |

## E. Source code, secrets a supply chain
| Projekt | Repository | Role |
|---|---|---|
| Semgrep | https://github.com/semgrep/semgrep | Statická analýza |
| OpenGrep | https://github.com/opengrep/opengrep | SAST a dataflow |
| Joern | https://github.com/joernio/joern | Code Property Graph |
| Gitleaks | https://github.com/gitleaks/gitleaks | Secrets discovery |
| TruffleHog | https://github.com/trufflesecurity/trufflehog | Secrets detekce |
| Syft | https://github.com/anchore/syft | SBOM |
| Grype | https://github.com/anchore/grype | Vulnerability scanning |
| Trivy | https://github.com/aquasecurity/trivy | Multi-purpose scanning |
| OSV-Scanner | https://github.com/google/osv-scanner | Dependency scanning |
| Checkov | https://github.com/bridgecrewio/checkov | IaC security |

## F. Cloud a kontejnery
| Projekt | Repository | Role |
|---|---|---|
| Prowler | https://github.com/prowler-cloud/prowler | Cloud posture |
| ScoutSuite | https://github.com/nccgroup/ScoutSuite | Cloud audit |
| Kubescape | https://github.com/kubescape/kubescape | Kubernetes security |
| Falco | https://github.com/falcosecurity/falco | Runtime detection |
| KICS | https://github.com/Checkmarx/kics | IaC scanning |
| kube-bench | https://github.com/aquasecurity/kube-bench | Kubernetes benchmark |
| Inspektor Gadget | https://github.com/inspektor-gadget/inspektor-gadget | eBPF observability |
| Terrascan | https://github.com/tenable/terrascan | IaC security |

## G. Mobile a reverse engineering
| Projekt | Repository | Role |
|---|---|---|
| MobSF | https://github.com/MobSF/Mobile-Security-Framework-MobSF | Mobile app security |
| JADX | https://github.com/skylot/jadx | Android decompiler |
| apktool | https://github.com/iBotPeaches/Apktool | APK reverse engineering |
| Frida | https://github.com/frida/frida | Dynamic instrumentation |
| Objection | https://github.com/sensepost/objection | Mobile runtime analysis |
| Ghidra | https://github.com/NationalSecurityAgency/ghidra | Reverse engineering |
| Rizin | https://github.com/rizinorg/rizin | Binary analysis |
| angr | https://github.com/angr/angr | Binary analysis framework |

## H. Threat intelligence a detekce
| Projekt | Repository | Role |
|---|---|---|
| MISP | https://github.com/MISP/MISP | Threat intelligence |
| OpenCTI | https://github.com/OpenCTI-Platform/opencti | CTI knowledge platform |
| YARA | https://github.com/VirusTotal/yara | Pattern detection |
| Sigma | https://github.com/SigmaHQ/sigma | Detekční pravidla |
| Zeek | https://github.com/zeek/zeek | Network monitoring |
| Suricata | https://github.com/OISF/suricata | Network IDS/IPS |
| Wireshark | https://github.com/wireshark/wireshark | Protocol analysis |

## I. AI security a orchestrace
| Projekt | Repository | Role |
|---|---|---|
| LangGraph | https://github.com/langchain-ai/langgraph | Stavová orchestrace |
| PydanticAI | https://github.com/pydantic/pydantic-ai | Typovaní agenti |
| Strix | https://github.com/usestrix/strix | AI security testing |
| PentAGI | https://github.com/vxcontrol/pentagi | Multi-agent workflow |
| Garak | https://github.com/NVIDIA/garak | LLM scanner |
| PyRIT | https://github.com/Azure/PyRIT | AI red teaming |
| NeMo Guardrails | https://github.com/NVIDIA/NeMo-Guardrails | Guardrails |
| promptfoo | https://github.com/promptfoo/promptfoo | LLM evals a red teaming |

## H5N1 Bounty Recon — nativní moduly

Vlastní moduly nejsou wrappery. Každý má vlastní logiku, datový model, testy a odpovědnost.

| ID | Modul | Odpovědnost | Priorita |
|---|---|---|---|
| H5N1-001 | Scope Guardian | Autorizační rozhodování | P0 |
| H5N1-002 | Bounty Intelligence | Extrakce pravidel a scope | P0 |
| H5N1-003 | Asset Graph | Graf aktiv a vztahů | P1 |
| H5N1-004 | Recon Fusion | Normalizace výsledků | P1 |
| H5N1-005 | Endpoint Intelligence | Klasifikace endpointů | P1 |
| H5N1-006 | JS Intelligence | Analýza JS artefaktů | P2 |
| H5N1-007 | API Behavior Mapper | Model API a stavů | P1 |
| H5N1-008 | AuthZ Researcher | Analýza autorizace | P1 |
| H5N1-009 | Vulnerability Correlator | Korelace signálů | P1 |
| H5N1-010 | Finding Validator | Reprodukovatelnost nálezů | P0 |
| H5N1-011 | False Positive Filter | Kvalifikace falešných pozitiv | P1 |
| H5N1-012 | Evidence Collector | Důkazy a provenance | P0 |
| H5N1-013 | Attack Path Analyzer | Korelace potvrzených slabin | P2 |
| H5N1-014 | Research Memory | Dlouhodobý stav výzkumu | P1 |
| H5N1-015 | Report Intelligence | Reporty s důkazy | P1 |
| H5N1-016 | Session Watchdog | Deadline, STOP a health | P0 |

## Manifest každého nástroje

Povinná metadata: ID, název, upstream URL, verze, licence, závislosti, schopnosti, omezení, vstupní a výstupní schéma, podporované platformy, resource profil, adapter verze, checksum, SBOM, bezpečnostní profil, povolené operace, stav ověření a benchmark výsledky.

## Přijímací brána
1. Ověřit původ repozitáře a licenci.
2. Zkontrolovat závislosti a instalační řetězec.
3. Otestovat v izolované laboratoři.
4. Validovat strojově čitelný výstup.
5. Ověřit scope enforcement.
6. Změřit přesnost, falešná pozitiva a opakovatelnost.
7. Schválit konkrétní provozní profil.

Počet kandidátů není počet nezávislých binárek ani schválených integrací. Překryvy se odstraní. Licence enginu automaticky nepokrývá externí šablony, pravidla, databáze ani obsah.