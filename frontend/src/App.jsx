import { useEffect, useState } from 'react'
import './App.css'

const API_ROOT = import.meta.env.VITE_API_ROOT || 'http://localhost:5000'

function App() {
  const [file, setFile] = useState(null)
  const [name, setName] = useState('')
  const [posts, setPosts] = useState([])
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')

  const loadPosts = async () => {
    try {
      const r = await fetch(`${API_ROOT}/api/posts`)
      const data = await r.json()
      setPosts(data)
    } catch (err) {
      console.error(err)
    }
  }

  useEffect(() => {
    loadPosts()
  }, [])

  const upload = async (event) => {
    event.preventDefault()
    if (!file) {
      setMessage('まず画像を選択してください')
      return
    }
    setLoading(true)
    const formData = new FormData()
    formData.append('image', file)
    formData.append('display_name', name || 'Unknown')

    try {
      const r = await fetch(`${API_ROOT}/api/upload`, {
        method: 'POST',
        body: formData,
      })
      const data = await r.json()
      if (!r.ok) {
        setMessage(data.error || 'アップロードに失敗しました')
      } else {
        setMessage(`🎉 投稿成功: ${data.rarity.toUpperCase()} (${data.effect})`)
        setFile(null)
        setName('')
        await loadPosts()
      }
    } catch (err) {
      console.error(err)
      setMessage('サーバーエラーが発生しました')
    }
    setLoading(false)
  }

  const deletePost = async (id) => {
    if (!window.confirm('本当にこの投稿を削除しますか？')) return
    try {
      const r = await fetch(`${API_ROOT}/api/posts/${id}`, { method: 'DELETE' })
      if (!r.ok) {
        const data = await r.json()
        setMessage(data.error || '削除に失敗しました')
      } else {
        setMessage('投稿を削除しました')
        await loadPosts()
      }
    } catch (err) {
      console.error(err)
      setMessage('削除エラーが発生しました')
    }
  }

  return (
    <div className="app">
      <header className="topbar">
        <div className="top-left">
          <div className="logo-circle">✨</div>
          <div>
            <h1>Rondom Polaroid</h1>
            <p>ランダムAI加工チェキ

            </p>
          </div>
        </div>
        <button className="icon-btn">🔔</button>
      </header>

      <section className="uploader card glass">
        <form onSubmit={upload}>
          <h2>Share Your Moment</h2>
          <p className="sub">写真を選んでチェキ投稿。AIがレアリティ付きで加工します。</p>
          <div className="dropzone" onClick={() => document.getElementById('file').click()}>
            {file ? (
              <div className="preview">
                <img src={URL.createObjectURL(file)} alt="プレビュー" />
              </div>
            ) : (
              <>
                <div className="drop-text">Tap to upload aesthetic photo</div>
                <div className="drop-hint">add_photo_alternate</div>
              </>
            )}
          </div>
          <input id="file" type="file" accept="image/*" className="hidden-file" onChange={(e) => setFile(e.target.files?.[0] || null)} />
          <label>キャプション</label>
          <input
            value={name}
            onChange={(e) => setName(e.target.value)}
            placeholder="例: 桜のチェキ"
          />
          <div className="tag-pills">
            <span className="pill">#Ethereal</span>
            <span className="pill">#Pastel</span>
          </div>
          <button type="submit" disabled={loading}>
            {loading ? '加工中...' : 'Post Moment'}
          </button>
          <p className="info">{message}</p>
        </form>
      </section>

      <section className="posts card">
        <div className="posts-head">
          <div>
            <h2>Recent Aesthetics</h2>
            <small>{posts.length} photos</small>
          </div>
          <span className="view-all">View All →</span>
        </div>
        {posts.length === 0 && <p className="empty">まだ投稿がありません。最初に投稿してみましょう。</p>}
        <div className="grid">
          {posts.map((p) => (
            <article key={p.id} className="post">
              <div className="media">
                <img src={`${API_ROOT}${p.filename ? `/api/file/${p.filename}` : ''}`} alt="投稿チェキ" />
                <div className="fav">♥</div>
              </div>
              <div className="meta">
                <div className="meta-top">
                  <strong>{p.display_name || '匿名'}</strong>
                  <button className="delete-btn" onClick={() => deletePost(p.id)}>削除</button>
                </div>
                <small>{p.effect} / {p.rarity}</small>
                <div className="tags">
                  {(p.tags || []).slice(0, 3).map((t) => <span key={t}>{t}</span>)}
                </div>
              </div>
            </article>
          ))}
        </div>
      </section>
    </div>
  )
}

export default App
