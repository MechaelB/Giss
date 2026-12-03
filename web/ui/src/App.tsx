import { Route, Routes } from "react-router-dom";

function HomePage(): JSX.Element {
  return <p>Карта объектов будет здесь.</p>;
}

function NotFoundPage(): JSX.Element {
  return <p>Страница не найдена.</p>;
}

export function App(): JSX.Element {
  return (
    <>
      <header>
        <h1>Giss</h1>
      </header>
      <main>
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="*" element={<NotFoundPage />} />
        </Routes>
      </main>
    </>
  );
}
