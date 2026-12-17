# Solar Pro 4 설정 — context 크기와 reasoning

교수님 지시: "solar pro4의 context 크기와 reasoning 설정을 확인하고 보고서를 작성하게 하라."
이 문서는 두 설정이 무엇이고, 어디서 확인·조정하는지를 적는다. 확인한 날짜는 2026-12-17.

## 두 설정의 현재 값

| 설정 | 값 | 출처 |
|---|---|---|
| context window | 524K 토큰 | OpenRouter의 `upstage/solar-pro4` 모델 페이지 |
| `reasoning_effort` | `none` · `minimal` · `low` · `medium` · `high` · `xhigh` · `max` | Upstage 공식 문서 (Reasoning) |
| `reasoning_effort` 기본값 | **꺼짐.** 파라미터를 주지 않거나 `null`이면 추론을 하지 않는다 | 같은 문서 |

`none`과 `minimal`은 꺼진 상태고 `low` 이상이 켜진 상태다. 켜면 응답의
`choices[0].message.reasoning`에 추론 흔적이 함께 온다.

## opencode에서 확인·조정하는 법

opencode는 `~/.config/opencode/opencode.json`(Windows는
`C:\Users\<사용자>\.config\opencode\opencode.json`)을 읽는다.
모델마다 `limit.context`·`limit.output`을 두고, 요청 본문에 넣을 값은 `body`에 쓴다.

```jsonc
{
  "provider": {
    "upstage": {
      "options": { "baseURL": "https://api.upstage.ai/v1" },
      "models": {
        "solar-pro4": {
          "limit": { "context": 524288, "output": 32768 },
          "body": { "reasoning_effort": "medium" }
        }
      }
    }
  }
}
```

- `limit.context`는 opencode가 **대화를 얼마나 보낼지** 정하는 값이다. 모델의
  실제 한계보다 작게 적어 두면 그만큼만 쓴다. 모델 한계보다 크게 적으면 API가 거절한다.
- `body`에 넣은 항목은 매 요청에 그대로 합쳐진다. `reasoning_effort`는 이 자리에 넣는다.
- 현재 쓰는 모델은 opencode 안에서 `/models`로 확인·변경한다.

**이 설정이 보고서를 바꾸는가.** 숫자·표·그림은 파이프라인이 만들고 모델은 문장만
쓰므로, 두 설정은 **문장의 길이와 짜임새만** 바꾼다. 같은 뼈대로 다시 돌리면
표와 숫자는 바이트 단위로 같아야 한다. 달라지면 스킬의 결함이다.

## API를 직접 쓸 때 (solar_write.py)

`scripts/solar_write.py`는 Upstage API를 직접 부른다. 설정은 명령줄로 준다.

```bash
export UPSTAGE_API_KEY=...        # 키는 환경변수로만. 파일·채팅·저장소에 쓰지 않는다
python3 skills/synthesis-route-report/scripts/solar_write.py \
  --in  report/imatinib-보고서.scaffold.md \
  --out report/imatinib-보고서.md \
  --reasoning-effort medium \
  --context-chars 3500
```

- `--reasoning-effort`: 위 7단계 중 하나. 주지 않으면 모형 기본값(꺼짐)이다.
- `--context-chars`: 슬롯마다 **보고서의 앞부분을 몇 글자나 함께 보낼지**다.
  모델의 context window가 아니라 이 스크립트가 정하는 양이고, 기본값은 3,500자다.
  슬롯이 29개이므로 한 번 실행에 그만큼씩 29번 보낸다.
- 실행하면 모델 이름, `reasoning_effort`, `--context-chars` 값을 먼저 찍는다.
  그 출력이 "어떤 설정으로 썼는지"의 기록이다.

## 기록할 것

재생성할 때마다 `docs/harness_runs.json`에 모델·`reasoning_effort`·소요 시간·도구
호출 수를 남긴다. 보고서 8.4절이 그 파일을 근거로 읽는다.
