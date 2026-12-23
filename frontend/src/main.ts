import { hideBrowserMenu } from './ui/browser-menu';
import { bootScale, syncScale } from './ui/ui-scale';

hideBrowserMenu();
bootScale();
void syncScale();
void import('./app').then((m) => m.startApp());
