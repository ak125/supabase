<?php 
session_start();
// parametres relatifs à la page
$typefile="standard";
// fichier de recuperation et d'affichage des parametres de la base de données
require_once('config/sql.conf.php');
// parametres relatifs à la page
$arianefile="connexion-inscription";
// fichier de recuperation et d'affichage des parametres du site
require_once('config/meta.conf.php');

//  UPDATE QUERY
$InsertResponseCode=0;
if((isset($_POST["SendReset"]))&&(isset($_POST["requestedmail"])))
{


    $requestedmail=$_POST['requestedmail'];
    

    $query_get_password = "SELECT * from ___XTR_CUSTOMER where CST_MAIL = '$requestedmail'";
    $request_get_password = $conn->query($query_get_password);
    if ($request_get_password->num_rows > 0) 
    {
    $rResetPswd = $request_get_password->fetch_assoc();
    // DONNEES MAIL
        $requestedmail = $rResetPswd['CST_MAIL'];
        $Cryptedmail = md5($requestedmail);

        $to  =  $requestedmail ;
        $toname = $rResetPswd['CST_CIVILITY']." ".$rResetPswd['CST_NAME']." ".$rResetPswd['CST_FNAME'];
        $subject = 'Récupération de votre mot de passe sur automecanik.com';
        $message = "<html>
                    <head>
                        <meta charset='utf-8' />
                        <title>".$domainname."</title>
                    </head>
                    <body>
                        <p>Cher ".$toname.",</p>
                        <p>
                            ".$domainname." vous prie de suivre ce lien pour réinitialiser votre mot de passe : 
                            <br>
                            <a href='".$domain."/pswd.proceed.html/".$Cryptedmail."' target='_blank'>Cliquez ici</a>
                        </p>
                        <p>
                            Equipe ".$domainname."
                            <br>
                            ".$domainwebsitetel."
                        </p>
                        <p  style='font-size:12px; color:#999999;'>
                            Cette adresse e-mail ne peut recevoir aucune r&eacute;ponse. Pour en savoir plus, consultez le Centre d'aide ".$domainname.".
                        </p>
                    </body>
                    </html>";
    // ENVOIE DU MAIL
        include ('config/mailin.sendinblue.php');
        $mailin = new Mailin('automecanik.seo@gmail.com', 'SENDINBLUE_API_KEY_REDACTED');
        //$mailin = new Mailin('automecanik.seo@gmail.com', 'SENDINBLUE_API_KEY_REDACTED');
        $mailin->
        addTo($to, $rResetPswd['CST_FNAME'])->
        setFrom('contact@automecanik.com', 'Automecanik.com')->
        setReplyTo('contact@automecanik.com','Automecanik.com')->
        setSubject($subject)->
        setText('Automecanik')->
        setHtml($message);
        if($mailin->send())
        {
            $InsertResponse = "Merci de consulter votre boite mail.";
            $InsertResponseCode=1;
        }
        else
        {
            $InsertResponse = "Une erreur est survenue lors d'envoie.";
            $InsertResponseCode=2;
        }
    }
    else
    {
        $InsertResponse = "Cet email n'existe pas.";
        $InsertResponseCode=2;
    }
}
// FIN UPDATE QUERY
?>
<!doctype html>
<html lang="<?php echo $hr; ?>">
<head>
<meta charset="utf-8">
<title><?php  echo $pagetitle; ?></title>
<meta name="title" content="<?php  echo $pagetitle; ?>" />
<meta name="description" content="<?php  echo $pagedescription; ?>" />
<meta name="keywords" content="<?php  echo $pagekeywords; ?>"/>
<meta name="robots" content="<?php echo $pageRobots; ?>" />
<meta name="viewport" content="width=device-width, initial-scale=1, shrink-to-fit=no">
<!-- Url de base du site -->
<base href="<?php echo $domain; ?>">
<!-- CSS -->
<style>
@import url('https://fonts.googleapis.com/css?family=Oswald:300,400,700&display=swap');
</style>
<link href="/system/bootstrap/css/bootstrap.min.css" rel="stylesheet" media="all">
<link href="/assets/css/<?php echo $hr;?>.css" rel="stylesheet" media="all">
</head>
<body class="BODY-MODAL">

<div class="container-fluid containerPage pb-0">
<div class="container-fluid containerinPage border-0 txt18 pt-0 pb-0">

    <!-- LINE --><!-- LINE --><!-- LINE --><!-- LINE --><!-- LINE --><!-- LINE --><!-- LINE --><!-- LINE -->    
    <div class="row">
        <div class="col-12 pb-3">
            Veuillez saisir l'adresse email associée à votre compte Automecanik.com et cliquez sur 'Envoyer le lien de réinitialisation'. Vous recevrez en quelques minutes un email contenant un lien qui vous permettra de créer un nouveau mot de passe.
        </div>
    </div>

    <div class="row">
      <div class="col-lg-12 text-center">
            <?php
            if($InsertResponseCode>0)
            {
            if($InsertResponseCode==1)
            {
            ?>
            <div class="response-green"><?php echo $InsertResponse ;?></div>
            <?php
            }
            else
            {
            ?>
            <div class="response-red"><?php echo $InsertResponse ;?></div>
            <?php
            }
            }
            ?>
      </div>
    </div>


    <?php
    if($InsertResponseCode!=1)
    {
    ?>
    <!-- FORMULAIRE -->     
    <form action="" method="post" role="form">
        
        <div class="row">
            <div class="col-12 pt-3 pb-3">
                Email *
                <input type="email" name="requestedmail" class="subscribe" required autocomplete="off"/> 
            </div>
            <div class="col-12 text-center">
                <input type="submit" class="subscribeSubmit" value="Envoyer le lien de réinitialisation" />
                <input type="hidden" name="SendReset" value="1">  
            </div>
        </div>

    </form>
    <!-- FIN FORMULAIRE -->
    <?php
    }
    ?>
    <!-- / LINE --><!-- / LINE --><!-- / LINE --><!-- / LINE --><!-- / LINE --><!-- / LINE --><!-- / LINE -->

</div>
</div>

</body>
</html>
<!-- JS Bootstrap -->
<script src="https://ajax.googleapis.com/ajax/libs/jquery/3.3.1/jquery.min.js"></script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/popper.js/1.14.0/umd/popper.min.js"></script>
<script src="/system/bootstrap/js/bootstrap.min.js"></script>
<!--[if lt IE 9]>
<script src="https://oss.maxcdn.com/html5shiv/3.7.3/html5shiv.min.js"></script>
<script src="https://oss.maxcdn.com/respond/1.4.2/respond.min.js"></script>
<![endif]-->