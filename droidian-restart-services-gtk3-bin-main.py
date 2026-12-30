#!/usr/bin/env python3

import gi
gi.require_version('Gtk', '3.0')
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import Gtk, GLib, GdkPixbuf
import subprocess
import os
import time
import threading

class AboutDialog(Gtk.Dialog):
    def __init__(self, parent):
        Gtk.Dialog.__init__(self, "About", parent, 0)
        self.set_default_size(400, 300)
        #
        ## Config About dialog box
        box = self.get_content_area()
        vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        vbox.set_border_width(10)
        box.add(vbox)
        #
        ## Add a logo
        image_path = "/usr/share/icons/Adwaita/symbolic/apps/droidian-restart-services-gtk3_48x48.png"  # Assegura't que tens un logo en aquest path / Ensure that you have a logo at this path.
        if os.path.exists(image_path):
           pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(image_path, 100, 100, True)
           logo = Gtk.Image.new_from_pixbuf(pixbuf)
           vbox.pack_start(logo, False, False, 0)
        #
        ## Title
        title = Gtk.Label()
        title.set_markup("<big><b>Droidian Restart Services GTK3</b></big>")
        vbox.pack_start(title, False, False, 0)
        #
        ## Description
        label_about = Gtk.Label()
        label_about.set_justify(Gtk.Justification.CENTER)
        label_about.set_markup("<i>GTK GUI to restart systemd services</i>")
        vbox.pack_start(label_about, False, False, 0)
        #
        ## Add a separator
        separator = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        vbox.pack_start(separator, False, False, 10)
        #
        ## Create label for about info
        label_about_info = Gtk.Label()
        label_about_info.set_line_wrap(True)
        label_about_info.set_justify(Gtk.Justification.CENTER)
        label_about_info.set_selectable(True)
        self.get_content_area().add(label_about_info)
        #
        ## Load about info
        about_file_path = "/usr/share/droidian-restart-services-gtk3/about.txt"
        formatted_text = "Information not available."
        if os.path.exists(about_file_path):
            with open(about_file_path, "r") as f:
                lines = f.readlines()
                formatted_text = ""
                for line in lines:
                    if not line:
                        continue
                    key, _, value = line.partition(": ")
                    if key and value:
                        # Escapar els caràcters especials en el valor abans d'afegir al markup
                        # Escape special characters in the value before adding it to the markup
                        escaped_value = GLib.markup_escape_text(value)
                        formatted_text += f"<b>{key}:</b> {escaped_value}\n"
                    else:
                        # Afegir el text sense formatar si no compleix el format clau: valor
                        # Add the text without formatting if it does not follow the key: value format.
                        formatted_text += line + "\n"
        #
        # Configurar el text amb Pango markup
        # Configure the text using Pango markup
        label_about_info.set_markup(formatted_text)
        #
        self.show_all()

class RestartServicesWindow(Gtk.Window):
    def __init__(self):
        Gtk.Window.__init__(self, title="Restart Systemd Services GTK3")
        self.set_default_size(800, 600)
        self.set_resizable(True)
        #
        ## Create the main vbox
        main_vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(main_vbox)
        ## Box1 top 10%
        box_top = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box_top.set_size_request(-1, 60) ## In pixels
        main_vbox.pack_start(box_top, False, False, 0)
        ## Box2 services 60%
        box_services = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box_services.set_size_request(-1, 480)  ## In pixels
        main_vbox.pack_start(box_services, False, False, 0)
        ## Box3 info 30%
        box_info = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        box_info.set_size_request(-1, 120) ## In pixels
        main_vbox.pack_start(box_info, False, False, 0)
        box_info_label = Gtk.Label()
        box_info_label.set_markup("Information:\n\nRestart the service that you want!")
        box_info_label.set_justify(Gtk.Justification.CENTER)
        box_info.pack_start(box_info_label, True, True, 0)
        ## Box4 misc remaining
        box_misc = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        main_vbox.pack_start(box_misc, False, False, 0)
        #
        ## Place a logo at the top of the window
        image_path = "/usr/share/icons/Adwaita/symbolic/apps/droidian-restart-services-gtk3_48x48.png"  # Assegura't que tens un logo en aquest path / Ensure that you have a logo at this path.
        if os.path.exists(image_path):
            pixbuf = GdkPixbuf.Pixbuf.new_from_file_at_scale(image_path, 40, 40, True)
            logo = Gtk.Image.new_from_pixbuf(pixbuf)
            box_top.pack_start(logo, False, False, 10)
        #
        ## Create restart services buttons
        # Section Network services
        separator = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        box_services.pack_start(separator, False, True, 10)
        label_net_dev_services = Gtk.Label(label="Network device services")
        box_services.pack_start(label_net_dev_services, True, True, 5)
        ## modem
        button_modem = Gtk.Button(label="Reboot Modem")
        button_modem.connect("clicked", self.reboot_modem)
        box_services.pack_start(button_modem, True, True, 0)
        ## ofono
        button_ofono = Gtk.Button(label="Restart ofono Service")
        button_ofono.connect("clicked", self.on_restart_clicked, "ofono", False)
        box_services.pack_start(button_ofono, True, True, 0)
        ## ModemManager
        button_MM = Gtk.Button(label="Restart ModemManager Service")
        button_MM.connect("clicked", self.on_restart_clicked, "ModemManager", False)
        box_services.pack_start(button_MM, True, True, 0)
        ## NetworkManager
        button_NM = Gtk.Button(label="Restart NetworkManager Service")
        button_NM.connect("clicked", self.on_restart_clicked, "NetworkManager", False)
        box_services.pack_start(button_NM, True, True, 0)
        ## sshd
        button_sshd = Gtk.Button(label="Restart sshd Service")
        button_sshd.connect("clicked", self.on_restart_clicked, "sshd", False)
        box_services.pack_start(button_sshd, True, True, 0)
        # Section Multiple net dev services
        separator = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        box_services.pack_start(separator, False, True, 10)
        label_net_dev_multi_services = Gtk.Label(label="Network device Multiple services")
        box_services.pack_start(label_net_dev_multi_services, True, True, 5)
        ## ofono+ModemManager
        button_ofono_MM = Gtk.Button(label="Restart ofono and ModemManager Services")
        button_ofono_MM.connect("clicked", lambda w: threading.Thread(target=self.restart_services, args=("ofono", "ModemManager", False)).start())
        box_services.pack_start(button_ofono_MM, True, True, 0)

        # Section daemons
        separator = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        box_services.pack_start(separator, False, True, 10)
        label_daemons = Gtk.Label(label="Daemons")
        box_services.pack_start(label_daemons, True, True, 10)
        ## Reload user daemons
        button_reload_user_daemons = Gtk.Button(label="Reload User Daemons")
        button_reload_user_daemons.connect("clicked", self.reload_daemons, True)
        box_services.pack_start(button_reload_user_daemons, True, True, 0)
        ## Reload system daemons
        button_reload_daemons = Gtk.Button(label="Reload System Daemons")
        button_reload_daemons.connect("clicked", self.reload_daemons, False)
        box_services.pack_start(button_reload_daemons, True, True, 0)
        # Section Other services
        separator = Gtk.Separator(orientation=Gtk.Orientation.HORIZONTAL)
        box_services.pack_start(separator, False, True, 5)
        label_other_services = Gtk.Label(label="Other services")
        box_services.pack_start(label_other_services, True, True, 5)
        ## Bluetooth
        button_bluetooth = Gtk.Button(label="Restart Bluetooth Service")
        button_bluetooth.connect("clicked", self.on_restart_clicked, "bluetooth", False)
        box_services.pack_start(button_bluetooth, True, True, 0)
        ## Pulseaudio
        button_pulseaudio = Gtk.Button(label="Restart Pulseaudio User Service")
        button_pulseaudio.connect("clicked", self.on_restart_clicked, "pulseaudio", True)
        box_services.pack_start(button_pulseaudio, True, True, 0)
        ## Foot server
        button_foot = Gtk.Button(label="Restart Foot Server User Service")
        button_foot.connect("clicked", self.on_restart_clicked, "foot-server", True)
        box_services.pack_start(button_foot, True, True, 0)
        ## Geoclue
        button_geoclue = Gtk.Button(label="Restart Geoclue Service")
        button_geoclue.connect("clicked", self.on_restart_clicked, "geoclue", False)
        box_services.pack_start(button_geoclue, True, True, 0)
        #
        ## Create misc buttons
        ## About
        button_about = Gtk.Button(label="About")
        button_about.connect("clicked", self.on_about_clicked)
        box_misc.pack_start(button_about, True, True, 0)
        ## Exit
        exit_button = Gtk.Button(label="Exit")
        exit_button.connect("clicked", Gtk.main_quit)
        box_misc.pack_start(exit_button, True, True, 0)

    def show_message_dialog(self, title, message, msg_type):
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=Gtk.DialogFlags.MODAL,
            message_type=msg_type,
            buttons=Gtk.ButtonsType.OK,
            text=message
        )
        dialog.set_title(title)
        dialog.run()
        dialog.destroy()
        # Returning False tells GLib to remove this from the idle loop
        return False

    def on_restart_clicked(self, widget, service_name, user_service):
        command = f"pkexec systemctl restart {service_name}"
        if user_service:
            command = f"systemctl --user restart {service_name}"
        try:
            subprocess.run(command, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            message = f"Service '{service_name}' restarted successfully."
            print(message)
            # Show success dialog
            GLib.idle_add(self.show_message_dialog, "Success", message, Gtk.MessageType.INFO)
        except subprocess.CalledProcessError as e:
            error_message = f"Error restarting service '{service_name}': {e.stderr.decode()}"
            print(error_message)
            # Show error dialog
            GLib.idle_add(self.show_message_dialog, "Error", error_message, Gtk.MessageType.ERROR)

    def restart_services(self, service1, service2, user_service):
        self.on_restart_clicked(service1, user_service)
        time.sleep(10)  # Espera 10 segons / Wait 10 seconds
        self.on_restart_clicked(service2, user_service)

    def reboot_modem(self, widget):
        command = "pkexec mmcli -m any -r"
        try:
            subprocess.run(command, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            message = "Modem rebooted successfully."
            print(message)
            # Show success dialog
            GLib.idle_add(self.show_message_dialog, "Success", message, Gtk.MessageType.INFO)
        except subprocess.CalledProcessError as e:
            error_message = f"Error rebooting modem: {e.stderr.decode()}"
            print(error_message)
            # Show error dialog
            GLib.idle_add(self.show_message_dialog, "Error", error_message, Gtk.MessageType.ERROR)

    def reload_daemons(self, widget, user_daemons):
        command = "pkexec systemctl daemon-reload"
        if user_daemons:
            command = "systemctl --user daemon-reload"
        try:
            subprocess.run(command, shell=True, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            message = "Daemons reloaded successfully."
            print(message)
            # Show success dialog
            GLib.idle_add(self.show_message_dialog, "Success", message, Gtk.MessageType.INFO)
        except subprocess.CalledProcessError as e:
            error_message = f"Error reloading daemons: {e.stderr.decode()}"
            print(error_message)
            # Show error dialog
            GLib.idle_add(self.show_message_dialog, "Error", error_message, Gtk.MessageType.ERROR)

    def on_about_clicked(self, widget):
        about_dialog = AboutDialog(self)
        about_dialog.run()
        about_dialog.destroy()

win = RestartServicesWindow()
win.connect("destroy", Gtk.main_quit)
win.show_all()
Gtk.main()
