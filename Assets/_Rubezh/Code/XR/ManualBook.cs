using UnityEngine;
using UnityEngine.XR.Interaction.Toolkit;
using UnityEngine.XR.Interaction.Toolkit.Interactables;

namespace Rubezh.XR
{
    // Мануал O-48 (Р-13): книжка на пюпитре у входа — порядок шагов и техника безопасности. Разворот —
    // две страницы-картинки (Art/Manual, docs/manual.md). Листать: Grip на правом уголке — вперёд, на
    // левом — назад, книжку можно не брать; в руке — Trigger листает вперёд, с последнего разворота на
    // обложку; отпущенная книжка возвращается на пюпитр. Страница — текстура в _BaseMap через
    // MaterialPropertyBlock, материал один на обе.
    public sealed class ManualBook : MonoBehaviour
    {
        private static readonly int BaseMap = Shader.PropertyToID("_BaseMap");

        [Tooltip("Страницы по порядку: 0 — левая первого разворота")]
        [SerializeField] private Texture2D[] pages;
        [SerializeField] private Renderer leftPage;
        [SerializeField] private Renderer rightPage;
        [SerializeField] private XRGrabInteractable book;
        [SerializeField] private XRSimpleInteractable nextCorner;
        [SerializeField] private XRSimpleInteractable prevCorner;
        [SerializeField] private AudioSource flipSound;

        private MaterialPropertyBlock _block;
        private Vector3 _homePosition;
        private Quaternion _homeRotation;

        public int Spread { get; private set; }
        public int SpreadCount => pages == null ? 0 : (pages.Length + 1) / 2;
        public Texture Left => Page(Spread * 2);
        public Texture Right => Page(Spread * 2 + 1);

        public void Configure(Texture2D[] pageTextures, Renderer left, Renderer right, XRGrabInteractable grab,
                              XRSimpleInteractable next, XRSimpleInteractable prev)
        {
            OnDisable();
            pages = pageTextures; leftPage = left; rightPage = right; book = grab; nextCorner = next; prevCorner = prev;
            Spread = 0;
            OnEnable();
        }

        private void Awake()
        {
            _homePosition = transform.position;
            _homeRotation = transform.rotation;
        }

        private void OnEnable()
        {
            if (book != null)
            {
                book.activated.AddListener(OnActivated);
                book.selectExited.AddListener(OnReleased);
            }
            if (nextCorner != null) nextCorner.selectEntered.AddListener(OnNext);
            if (prevCorner != null) prevCorner.selectEntered.AddListener(OnPrev);
            Show();
        }

        private void OnDisable()
        {
            if (book != null)
            {
                book.activated.RemoveListener(OnActivated);
                book.selectExited.RemoveListener(OnReleased);
            }
            if (nextCorner != null) nextCorner.selectEntered.RemoveListener(OnNext);
            if (prevCorner != null) prevCorner.selectEntered.RemoveListener(OnPrev);
        }

        private void OnActivated(ActivateEventArgs args) => Next(true);

        private void OnReleased(SelectExitEventArgs args)
        {
            if (book.isSelected) return;
            transform.SetPositionAndRotation(_homePosition, _homeRotation);
            if (TryGetComponent<Rigidbody>(out var body) && !body.isKinematic) body.linearVelocity = body.angularVelocity = Vector3.zero;
        }
        private void OnNext(SelectEnterEventArgs args) => Next(false);
        private void OnPrev(SelectEnterEventArgs args) => Prev();

        public void Next(bool wrap)
        {
            if (SpreadCount == 0) return;
            if (Spread + 1 < SpreadCount) Turn(Spread + 1);
            else if (wrap) Turn(0);
        }

        public void Prev()
        {
            if (Spread > 0) Turn(Spread - 1);
        }

        private void Turn(int spread)
        {
            Spread = spread;
            Show();
            if (flipSound != null) flipSound.Play();
        }

        private Texture Page(int i) => pages != null && i >= 0 && i < pages.Length ? pages[i] : null;

        private void Show()
        {
            _block ??= new MaterialPropertyBlock();
            Apply(leftPage, Left);
            Apply(rightPage, Right);
        }

        private void Apply(Renderer page, Texture texture)
        {
            if (page == null) return;
            page.enabled = texture != null;
            if (texture == null) return;
            page.GetPropertyBlock(_block);
            _block.SetTexture(BaseMap, texture);
            page.SetPropertyBlock(_block);
        }
    }
}
