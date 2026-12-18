import { Component, ElementRef, HostListener, input, signal, viewChild } from '@angular/core';
import { LucideAngularModule, UserRound } from 'lucide-angular';
import { words } from './i18n';

interface Session {
  enabled: boolean;
  name?: string;
  email?: string;
  csrf?: string;
  remaining?: number;
}
type Mode = 'login' | 'register' | 'profile' | 'password' | 'delete' | 'logout';

@Component({
  selector: 'dl-account',
  imports: [LucideAngularModule],
  templateUrl: './account.html',
  styles: [
    `
      dialog {
        color: var(--ink);
        text-align: left;
      }
      form {
        display: grid;
        gap: 16px;
        overflow-wrap: anywhere;
      }
      input,
      label {
        min-width: 0;
        width: 100%;
      }
      .actions {
        flex-wrap: wrap;
      }
      .danger {
        color: var(--ink);
        border-color: #db5361;
      }
      .trigger span {
        white-space: nowrap;
        overflow: hidden;
        text-overflow: ellipsis;
      }
      .trigger lucide-icon {
        flex-shrink: 0;
      }
      p {
        margin: 0;
      }
    `,
  ],
})
export class Account {
  en = input.required<boolean>();
  icon = UserRound;
  dialog = viewChild<ElementRef<HTMLDialogElement>>('dialog');
  session = signal<Session>({ enabled: false });
  error = signal('');
  busy = signal(false);
  mode: Mode = 'login';
  private channel =
    typeof BroadcastChannel === 'function' ? new BroadcastChannel('dl-auth') : undefined;

  private revision = 0;
  private deadline?: ReturnType<typeof setTimeout>;
  private initialized = false;

  constructor() {
    if (this.channel) this.channel.onmessage = () => void this.refresh();
    void this.refresh();
  }
  t(key: string) {
    return words[key]?.[this.en() ? 1 : 0] ?? key;
  }
  private notifyTabs() {
    if (this.channel) this.channel.postMessage('changed');
    else {
      try {
        localStorage.setItem('dl-account-change', String(Date.now()));
      } catch {
        /* Visibility checks work when storage is disabled. */
      }
    }
  }
  @HostListener('window:storage', ['$event'])
  storageChanged(event: StorageEvent) {
    if (event.key === 'dl-account-change') void this.refresh();
  }
  @HostListener('document:visibilitychange')
  visible() {
    if (document.visibilityState === 'visible' && this.session().enabled && !this.busy())
      void this.refresh();
  }
  private async refresh() {
    const revision = ++this.revision;
    clearTimeout(this.deadline);
    try {
      const response = await fetch('/api/v1/auth/session');
      if (!response.ok) throw Error();
      const next: Session = await response.json();
      if (revision !== this.revision) return;
      if (this.initialized && next.csrf !== this.session().csrf) {
        location.reload();
        return;
      }
      this.initialized = true;
      this.session.set(next);
      if (next.csrf && next.remaining !== undefined) {
        this.deadline = setTimeout(
          () => void this.refresh(),
          Math.min(2147483647, Math.ceil(next.remaining * 1000) + 100),
        );
      }
    } catch {
      if (revision !== this.revision) return;
      this.deadline = setTimeout(() => void this.refresh(), 15000);
      this.error.set('error');
    }
  }
  @HostListener('window:pageshow', ['$event'])
  restored(event: PageTransitionEvent) {
    if (event.persisted && this.session().enabled) location.reload();
  }
  open() {
    void this.refresh();
    this.switchTo(this.session().csrf ? 'profile' : 'login');
    this.dialog()?.nativeElement.showModal();
  }
  switchTo(mode: Mode) {
    this.dialog()?.nativeElement.querySelector('form')?.reset();
    this.mode = mode;
    this.error.set('');
  }
  async submit(event: SubmitEvent) {
    event.preventDefault();
    if (this.busy()) return;
    const form = event.target as HTMLFormElement;
    const data = Object.fromEntries(new FormData(form));
    this.busy.set(true);
    this.error.set('');
    try {
      const response = await fetch('/api/v1/auth/' + this.mode, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'X-DataLens': '1',
          'X-CSRF': this.session().csrf ?? '',
        },
        body: JSON.stringify(data),
      });
      if (!response.ok) {
        if ([401, 403].includes(response.status) && this.session().csrf) await this.refresh();
        this.error.set(
          response.status === 429 ? 'busy' : response.status >= 500 ? 'error' : 'accountError',
        );
        return;
      }
      form.reset();
      if (this.mode === 'profile') {
        await this.refresh();
        this.notifyTabs();
        if (!this.error()) this.dialog()?.nativeElement.close();
        return;
      }
      this.notifyTabs();
      location.reload();
    } catch {
      this.error.set('error');
    } finally {
      this.busy.set(false);
    }
  }
}
