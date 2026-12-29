// SSEのレスポンスを読み取り、届いたデータを順に返す関数 --- (※1)
// 通常のデータはJSONから復元したオブジェクト、完了合図は { done: true } を返す
export async function* readSse(response) {
  // ReadableStreamを取得してデコードの準備をする --- (※2)
  const reader = response.body.getReader();
  const decoder = new TextDecoder("utf-8");
  let buffer = "";

  // ストリームからデータが届くたびに繰り返し読み取る --- (※3)
  while (true) {
    const { done, value } = await reader.read();
    if (done) return;

    buffer += decoder.decode(value, { stream: true });
    // SSEの区切り（\n\n）でメッセージを分割する --- (※4)
    const parts = buffer.split("\n\n");
    buffer = parts.pop(); // 未完成の末尾はバッファに残す

    for (const part of parts) {
      const line = part.trim();
      if (!line.startsWith("data:")) continue;

      // 「data: 」の後ろの内容を取り出す --- (※5)
      const payload = line.replace(/^data:\s*/, "");
      if (payload === "[DONE]") {
        yield { done: true };
        return;
      }
      try {
        yield JSON.parse(payload);
      } catch (e) {
        console.warn("JSONパース失敗:", e, payload);
      }
    }
  }
}
