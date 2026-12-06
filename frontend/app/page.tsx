import { ProfitCalculator } from "@/components/ProfitCalculator";
import { RequireLogin } from "@/components/RequireLogin";

/** トップページ。ログイン中の人にだけ、利益計算の登録画面と結果画面を表示する */
export default function Home() {
  return (
    <main>
      <RequireLogin>
        <ProfitCalculator />
      </RequireLogin>
    </main>
  );
}
