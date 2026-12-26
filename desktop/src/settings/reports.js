// Summary of the three project reports linked from the original benchmark tab.
const reports = {
  en: [
    'Hy-MT3 1.8B produced more translation errors and unexpected outputs than PLaMo 3 2B in these tests.',
    'Of the three history formats tested, the project recommends supplying previous source segments only.',
    'The tests compared 0, 3, 6 and 8 segments. The recommended setting for PLaMo 3 is 3.',
  ],
  zh_TW: [
    '這組測試中，Hy-MT3 1.8B 的翻譯錯誤和異常輸出多於 PLaMo 3 2B。',
    '專案比較了三種歷史上下文格式，建議只提供先前的原文。',
    '測試比較了 0、3、6 和 8 段上下文，建議 PLaMo 3 使用前 3 段原文。',
  ],
  zh: [
    '这组测试中，Hy-MT3 1.8B 的翻译错误和异常输出多于 PLaMo 3 2B。',
    '项目比较了三种历史上下文格式，建议只提供之前的原文。',
    '测试比较了 0、3、6 和 8 段上下文，建议 PLaMo 3 使用前 3 段原文。',
  ],
  ja: [
    'このテストでは、Hy-MT3 1.8B のほうが PLaMo 3 2B より誤訳や異常な出力が多く見られました。',
    '履歴の形式を 3 種類比較した結果、過去の原文のみを渡す方法が推奨されています。',
    '履歴を 0、3、6、8 件で比較しました。PLaMo 3 では直近の原文 3 件が推奨されています。',
  ],
}

export function reportNames(locale) {
  const names = ['hy_mt3_plamo_vs', 'plamo_history_strategies', 'plamo_history_values']
  return names.map((name, index) => ({
    file: name + '.' + locale.replace('_', '-') + '.md',
    description: (reports[locale] || reports.en)[index],
  }))
}
