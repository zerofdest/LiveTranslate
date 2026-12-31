// Summary of the six project reports linked from the benchmark tab.
const reports = {
  en: [
    'Hy-MT3 1.8B produced more translation errors and unexpected outputs than PLaMo 3 2B in these tests.',
    'Of the three history formats tested, the project recommends supplying previous source segments only.',
    'The tests compared 0, 3, 6 and 8 segments. The recommended setting for PLaMo 3 is 3.',
    'For Japanese ASR segmentation, the recommended clause-break threshold is 18 content characters, with at least 5 content characters remaining after the split and a maximum segment length of 42 characters.',
    'On input #1446, PLaMo 3 looped in all six trials with an empty context field and in none when the field was omitted.',
    'On this Japanese recording, Haas-ja v1.5 had 106 suspected omissions and Cohere 2 had 58. Cohere produced 484 cues of at least 30 characters without common punctuation, compared with 29 for Haas.',
  ],
  zh_TW: [
    '這組測試中，Hy-MT3 1.8B 的翻譯錯誤和異常輸出多於 PLaMo 3 2B。',
    '專案比較了三種歷史上下文格式，建議只提供先前的原文。',
    '測試比較了 0、3、6 和 8 段上下文，建議 PLaMo 3 使用前 3 段原文。',
    '日語 ASR 切分建議採用 18 個有效字符的讀點切分閾值，切分後至少剩餘 5 個有效字符，最大段落長度維持 42 字符。有效字符不包含標點與空格。',
    '在第 1446 筆測試中，PLaMo 3 保留空白 context 欄位時，6 次都出現重複輸出。省略欄位後，6 次都正常結束。',
    '這份日語樣本中，Haas-ja v1.5 有 106 處疑似漏句，Cohere 2 有 58 處。至少 30 字且沒有常用標點的字幕，Cohere 有 484 條，Haas 有 29 條。',
  ],
  zh: [
    '这组测试中，Hy-MT3 1.8B 的翻译错误和异常输出多于 PLaMo 3 2B。',
    '项目比较了三种历史上下文格式，建议只提供之前的原文。',
    '测试比较了 0、3、6 和 8 段上下文，建议 PLaMo 3 使用前 3 段原文。',
    '日语 ASR 切分建议采用 18 个有效字符的顿号切分阈值，切分后至少剩余 5 个有效字符，最大段落长度维持 42 字符。有效字符不包含标点与空格。',
    '在第 1446 条样本上，PLaMo 3 保留空的 context 字段时，6 次均出现重复输出。省略该字段后，6 次均正常结束。',
    '这份日语样本中，Haas-ja v1.5 有 106 处疑似漏句，Cohere 2 有 58 处。至少 30 字且没有常用标点的字幕，Cohere 有 484 条，Haas 有 29 条。',
  ],
  ja: [
    'このテストでは、Hy-MT3 1.8B のほうが PLaMo 3 2B より誤訳や異常な出力が多く見られました。',
    '履歴の形式を 3 種類比較した結果、過去の原文のみを渡す方法が推奨されています。',
    '履歴を 0、3、6、8 件で比較しました。PLaMo 3 では直近の原文 3 件が推奨されています。',
    '日本語 ASR の分割では、読点による分割の閾値を18文字、分割後の最小残存文字数を5文字とし、最大セグメント長を42文字に維持することを推奨します。閾値と残存文字数には句読点や空白を含めません。',
    'サンプル #1446 では、PLaMo 3 に空の context フィールドを渡すと全6回で出力がループし、省略すると全6回で正常に終了しました。',
    'この日本語音声では、発話の抜けが疑われる箇所は Haas-ja v1.5 で 106 件、Cohere 2 で 58 件でした。30 字以上で主な句読記号がない字幕は、Cohere が 484 件、Haas が 29 件でした。',
  ],
}

export function reportNames(locale) {
  const suffix = locale.replace('_', '-')

  return [
    'hy_mt3_plamo_vs',
    'plamo_history_strategies',
    'plamo_history_values',
    'split_parameters',
    'plamo_empty_context',
    'idI9Ovc5I2A_Haas_Cohere_review',
  ].map((name, index) => ({
    file: `${name}.${suffix}.md`,
    description: reports[locale][index],
  }))
}
