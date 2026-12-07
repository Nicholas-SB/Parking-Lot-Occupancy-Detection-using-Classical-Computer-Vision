import "./Header.css";

function Header() {
  return (
    <header className="topbar">
      <div className="topbar-inner">
        <div className="brand">
          <span className="brand-mark" aria-hidden="true">P</span>
          Parkview
        </div>
      </div>
    </header>
  );
}

export default Header;
