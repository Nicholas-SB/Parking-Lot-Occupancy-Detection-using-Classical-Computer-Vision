import "./Header.css";

function Header() {
  return (
    <header className="topbar">
      <a className="brand" href="#" aria-label="Parkview home">
        <span className="brand-mark" aria-hidden="true">P</span>
        Parkview
      </a>
    </header>
  );
}

export default Header;
